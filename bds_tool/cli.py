"""CLI interface for BDS Tool using Click + Rich."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress
from rich.panel import Panel
from rich import box

from bds_tool.config import DEFAULT_PAGES, PROPERTY_TYPES
from bds_tool.models import SearchQuery
from bds_tool.parser import parse_all_pages
from bds_tool.scraper import scrape_pages
from bds_tool.storage import Storage
from bds_tool.url_builder import build_search_urls, build_custom_urls
from bds_tool import analyzer

console = Console()
storage = Storage()


@click.group()
@click.version_option(version="0.1.0", prog_name="bds-tool")
def cli():
    """🏠 BDS Tool - Tìm kiếm bất động sản Việt Nam."""
    pass


@cli.command()
@click.argument("address")
@click.option("--type", "prop_type", default="ban", type=click.Choice(["ban", "cho-thue"]), help="Loại: bán hoặc cho thuê")
@click.option("--category", "cat", default="can-ho", help="Loại BĐS: can-ho, nha-rieng, dat, nha-pho, ...")
@click.option("--pages", default=DEFAULT_PAGES, help="Số trang cần scrape")
@click.option("--url", "custom_url", default=None, help="URL batdongsan.com.vn trực tiếp")
@click.option("--no-save", is_flag=True, help="Không lưu vào database")
def search(address: str, prop_type: str, cat: str, pages: int, custom_url: str, no_save: bool):
    """🔍 Tìm kiếm bất động sản theo địa chỉ.

    Ví dụ:
        bds search "Haven Park" --pages 3
        bds search "Quận 7" --type ban --category nha-rieng
        bds search "" --url "https://batdongsan.com.vn/ban-can-ho-chung-cu-quan-2"
    """
    if custom_url:
        urls = build_custom_urls(custom_url, pages)
        console.print(f"[cyan]🔗 Sử dụng URL: {custom_url}[/cyan]")
    else:
        urls = build_search_urls(address, prop_type, cat, pages)
        console.print(f"[cyan]🔍 Tìm kiếm: [bold]{address}[/bold] ({prop_type}/{cat})[/cyan]")

    console.print(f"[dim]📄 {len(urls)} trang sẽ được scrape[/dim]")
    for i, url in enumerate(urls, 1):
        console.print(f"  [dim]{i}. {url}[/dim]")

    console.print()
    console.print("[yellow]⏳ Đang mở trình duyệt... (Cloudflare bypass cần GUI)[/yellow]")

    def on_progress(current, total, url):
        console.print(f"  [green]📥 [{current}/{total}] {url}[/green]")

    html_pages = scrape_pages(urls, on_progress=on_progress)

    if not html_pages:
        console.print("[red]❌ Không scrape được trang nào![/red]")
        return

    console.print(f"\n[green]✅ Đã tải {len(html_pages)} trang[/green]")
    console.print("[cyan]🔄 Đang phân tích dữ liệu...[/cyan]")

    listings = parse_all_pages(html_pages)
    console.print(f"[green]✅ Tìm thấy {len(listings)} tin đăng[/green]\n")

    if not listings:
        console.print("[yellow]⚠️ Không tìm thấy tin đăng nào. Có thể HTML structure đã thay đổi.[/yellow]")
        return

    _display_listings_table(listings[:20])

    if not no_save:
        saved = storage.save_listings(listings, address)
        storage.log_search(address, prop_type, cat, pages, len(listings))
        console.print(f"\n[green]💾 Đã lưu {saved} tin đăng vào database[/green]")


@cli.command()
@click.argument("address")
def history(address: str):
    """📊 Xem lịch sử biến động giá.

    Ví dụ: bds history "Haven Park"
    """
    df = analyzer.get_price_trend(storage, address)

    if df.empty:
        console.print(f"[yellow]⚠️ Chưa có dữ liệu giá cho '{address}'. Hãy search trước![/yellow]")
        return

    table = Table(title=f"📊 Biến động giá - {address}", box=box.ROUNDED)
    table.add_column("Ngày", style="cyan")
    table.add_column("Số tin", justify="right")
    table.add_column("Giá TB (tỷ)", justify="right", style="green")
    table.add_column("Giá thấp (tỷ)", justify="right", style="blue")
    table.add_column("Giá cao (tỷ)", justify="right", style="red")
    table.add_column("TB/m² (tr)", justify="right", style="magenta")

    for _, row in df.iterrows():
        table.add_row(
            str(row.get("date", "")),
            str(int(row.get("count", 0))),
            f"{row['avg_price']:.2f}" if row.get("avg_price") else "-",
            f"{row['min_price']:.2f}" if row.get("min_price") else "-",
            f"{row['max_price']:.2f}" if row.get("max_price") else "-",
            f"{row['avg_price_per_m2']:.1f}" if row.get("avg_price_per_m2") else "-",
        )

    console.print(table)

    bedroom_df = analyzer.compare_by_bedrooms(storage, address)
    if not bedroom_df.empty:
        console.print()
        bt = Table(title="🛏️ So sánh theo số phòng ngủ", box=box.ROUNDED)
        bt.add_column("PN", justify="center", style="cyan")
        bt.add_column("Số tin", justify="right")
        bt.add_column("Giá TB (tỷ)", justify="right", style="green")
        bt.add_column("Min (tỷ)", justify="right", style="blue")
        bt.add_column("Max (tỷ)", justify="right", style="red")
        bt.add_column("DT TB (m²)", justify="right")
        bt.add_column("TB/m² (tr)", justify="right", style="magenta")

        for _, row in bedroom_df.iterrows():
            bt.add_row(
                str(int(row["bedrooms"])),
                str(int(row["count"])),
                f"{row['avg_price']:.2f}",
                f"{row['min_price']:.2f}",
                f"{row['max_price']:.2f}",
                f"{row['avg_area']:.1f}" if row.get("avg_area") else "-",
                f"{row['avg_price_m2']:.1f}" if row.get("avg_price_m2") else "-",
            )
        console.print(bt)


@cli.command()
@click.argument("address", required=False)
def contacts(address: str):
    """📇 Xem thông tin liên hệ agents/brokers.

    Ví dụ: bds contacts "Haven Park"
    """
    results = storage.get_contacts(address)

    if not results:
        console.print("[yellow]⚠️ Chưa có thông tin contacts[/yellow]")
        return

    table = Table(title="📇 Agents / Brokers", box=box.ROUNDED)
    table.add_column("#", justify="right", style="dim")
    table.add_column("Tên", style="cyan bold")
    table.add_column("SĐT", style="green")
    table.add_column("Khu vực", style="yellow")

    for i, c in enumerate(results, 1):
        phones = c.get("phone_numbers", [])
        phone_str = ", ".join(phones) if phones else "[dim]—[/dim]"
        table.add_row(str(i), c["agent_name"], phone_str, c.get("location", ""))

    console.print(table)
    console.print(f"\n[dim]Tổng: {len(results)} agents[/dim]")


@cli.command()
@click.option("--address", default=None, help="Lọc theo địa chỉ search")
@click.option("--format", "fmt", default="csv", type=click.Choice(["csv"]), help="Định dạng xuất")
@click.option("--output", "-o", default=None, help="Đường dẫn file output")
def export(address: str, fmt: str, output: str):
    """📥 Xuất dữ liệu ra file CSV.

    Ví dụ: bds export --address "Haven Park" -o haven_park.csv
    """
    if not output:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        addr_slug = (address or "all").replace(" ", "_").lower()
        output = f"bds_export_{addr_slug}_{timestamp}.csv"

    path = analyzer.export_to_csv(storage, output, address)
    if path:
        console.print(f"[green]✅ Đã xuất ra: {path}[/green]")
    else:
        console.print("[yellow]⚠️ Không có dữ liệu để xuất[/yellow]")


@cli.command()
@click.argument("address", required=False)
def stats(address: str):
    """📈 Xem thống kê tổng quan.

    Ví dụ: bds stats "Haven Park"
    """
    data = storage.get_stats(address)

    title = f"📈 Thống kê - {address}" if address else "📈 Thống kê tổng quan"
    panel_content = (
        f"📋 Tổng tin đăng: [bold]{data['total_listings']}[/bold]\n"
        f"🔍 Tổng lần search: [bold]{data['total_searches']}[/bold]\n"
    )

    if data.get("avg_price_billion"):
        panel_content += (
            f"\n💰 Giá trung bình: [green]{data['avg_price_billion']:.2f} tỷ[/green]\n"
            f"📉 Giá thấp nhất: [blue]{data['min_price_billion']:.2f} tỷ[/blue]\n"
            f"📈 Giá cao nhất: [red]{data['max_price_billion']:.2f} tỷ[/red]\n"
        )
        if data.get("avg_price_per_m2"):
            panel_content += f"📐 TB giá/m²: [magenta]{data['avg_price_per_m2']:.1f} tr/m²[/magenta]\n"

    console.print(Panel(panel_content, title=title, box=box.ROUNDED))

    recent = storage.get_search_history(5)
    if recent:
        console.print()
        ht = Table(title="🕐 Lịch sử search gần đây", box=box.SIMPLE)
        ht.add_column("Thời gian", style="dim")
        ht.add_column("Địa chỉ", style="cyan")
        ht.add_column("Loại")
        ht.add_column("Kết quả", justify="right", style="green")

        for h in recent:
            ht.add_row(
                h.get("searched_at", "")[:16],
                h.get("address", ""),
                f"{h.get('property_type', '')}/{h.get('category', '')}",
                str(h.get("total_results", 0)),
            )
        console.print(ht)


def _display_listings_table(listings, max_title_len: int = 50):
    """Display listings in a rich table."""
    table = Table(title="🏠 Kết quả tìm kiếm", box=box.ROUNDED, show_lines=True)
    table.add_column("#", justify="right", style="dim", width=3)
    table.add_column("Tiêu đề", style="cyan", max_width=50)
    table.add_column("Giá", justify="right", style="green bold", width=12)
    table.add_column("DT", justify="right", width=10)
    table.add_column("Giá/m²", justify="right", style="magenta", width=12)
    table.add_column("PN", justify="center", width=3)
    table.add_column("Khu vực", style="yellow", max_width=25)
    table.add_column("Agent", style="dim", max_width=20)

    for i, l in enumerate(listings, 1):
        title = l.title[:max_title_len] + "..." if len(l.title) > max_title_len else l.title
        table.add_row(
            str(i),
            title,
            l.price_raw or "-",
            l.area_raw or "-",
            l.price_per_m2_raw or "-",
            str(l.bedrooms) if l.bedrooms else "-",
            l.location or "-",
            l.agent_name or "-",
        )

    console.print(table)


if __name__ == "__main__":
    cli()
