from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from src.utils import banner, APP_NAME, VERSION
from src.network_scanner import ping_sweep
from src.port_scanner import scan_common_ports
from src.web_checker import check_security_headers, check_robots
from src.password_tools import generate_password, check_strength
from src.hash_tools import md5, sha256
from src.report_writer import save_txt, save_json, ensure_reports_dir


console = Console()

LEGAL_NOTICE = """
⚠️ LEGAL DISCLAIMER ⚠️

This toolkit is for EDUCATIONAL and AUTHORIZED security testing only.

You are allowed to use this tool ONLY if:
✅ You own the system/network
OR
✅ You have permission to test it

❌ Do NOT use this tool on random websites or networks.
That may be illegal.

By continuing, you accept full responsibility.
"""


def show_legal_notice():
    console.clear()
    console.print(Panel.fit(LEGAL_NOTICE, title="Legal Warning", style="bold red"))

    answer = console.input("\n[bold yellow]Type YES to continue: [/bold yellow]").strip()
    if answer.upper() != "YES":
        console.print("\n[bold red]Exiting... Legal notice not accepted.[/bold red]")
        exit()


def show_menu():
    console.clear()
    console.print(banner(), style="bold green")
    console.print(f"[bold cyan]{APP_NAME}[/bold cyan] [white]v{VERSION}[/white]\n")

    console.print("[bold yellow]1)[/bold yellow] Ping Sweep (Find Live Hosts)")
    console.print("[bold yellow]2)[/bold yellow] Port Scanner (Common Ports)")
    console.print("[bold yellow]3)[/bold yellow] Website Security Header Checker")
    console.print("[bold yellow]4)[/bold yellow] robots.txt Checker")
    console.print("[bold yellow]5)[/bold yellow] Password Generator")
    console.print("[bold yellow]6)[/bold yellow] Password Strength Checker")
    console.print("[bold yellow]7)[/bold yellow] Hash Generator (MD5 / SHA256)")
    console.print("[bold yellow]8)[/bold yellow] Exit\n")


def option_ping_sweep():
    prefix = console.input("[bold cyan]Enter network prefix (example 192.168.1): [/bold cyan]")

    console.print("\n[bold green]Scanning network...[/bold green]\n")
    live_hosts = ping_sweep(prefix)

    if not live_hosts:
        console.print("[bold red]No live hosts found.[/bold red]")
        return

    table = Table(title="Live Hosts Found")
    table.add_column("IP Address", style="cyan")

    for host in live_hosts:
        table.add_row(host)

    console.print(table)

    report_text = "\n".join(live_hosts)
    file_saved = save_txt("ping_sweep", report_text)
    console.print(f"\n[bold green]Saved report:[/bold green] {file_saved}")


def option_port_scan():
    target = console.input("[bold cyan]Enter target IP or domain: [/bold cyan]")

    console.print("\n[bold green]Scanning common ports...[/bold green]\n")
    open_ports = scan_common_ports(target)

    if not open_ports:
        console.print("[bold red]No open common ports found.[/bold red]")
        return

    table = Table(title=f"Open Ports on {target}")
    table.add_column("Port", style="cyan")
    table.add_column("Service", style="magenta")

    for item in open_ports:
        table.add_row(str(item["port"]), item["service"])

    console.print(table)

    report_data = {"target": target, "open_ports": open_ports}
    file_saved = save_json("port_scan", report_data)
    console.print(f"\n[bold green]Saved report:[/bold green] {file_saved}")


def option_web_check():
    url = console.input("[bold cyan]Enter URL (example https://example.com): [/bold cyan]")

    console.print("\n[bold green]Checking security headers...[/bold green]\n")
    report = check_security_headers(url)

    if "error" in report:
        console.print(f"[bold red]Error:[/bold red] {report['error']}")
        return

    console.print(Panel.fit(
        f"Status Code: {report['status_code']}\nHTTPS: {report['https']}",
        title="Website Info"
    ))

    if report["missing_headers"]:
        console.print("\n[bold red]Missing Security Headers:[/bold red]")
        for h in report["missing_headers"]:
            console.print(f"- {h}")
    else:
        console.print("\n[bold green]All major security headers are present.[/bold green]")

    file_saved = save_json("web_security_headers", report)
    console.print(f"\n[bold green]Saved report:[/bold green] {file_saved}")


def option_robots_check():
    url = console.input("[bold cyan]Enter URL (example https://example.com): [/bold cyan]")

    console.print("\n[bold green]Checking robots.txt...[/bold green]\n")
    found, content = check_robots(url)

    if not found:
        console.print("[bold red]robots.txt not found.[/bold red]")
        return

    console.print("[bold green]robots.txt FOUND[/bold green]\n")
    console.print(content)

    file_saved = save_txt("robots_txt", content)
    console.print(f"\n[bold green]Saved report:[/bold green] {file_saved}")


def option_password_generate():
    length_input = console.input("[bold cyan]Enter password length (default 16): [/bold cyan]")
    length = 16

    if length_input.strip().isdigit():
        length = int(length_input)

    password = generate_password(length)
    console.print(f"\n[bold green]Generated Password:[/bold green] {password}")

    file_saved = save_txt("generated_password", password)
    console.print(f"\n[bold green]Saved report:[/bold green] {file_saved}")


def option_password_strength():
    password = console.input("[bold cyan]Enter password to test: [/bold cyan]")

    strength, tips = check_strength(password)

    console.print(f"\n[bold yellow]Strength:[/bold yellow] {strength}")

    if tips:
        console.print("\n[bold red]Suggestions:[/bold red]")
        for tip in tips:
            console.print(f"- {tip}")
    else:
        console.print("\n[bold green]Password is excellent.[/bold green]")


def option_hash_generator():
    text = console.input("[bold cyan]Enter text to hash: [/bold cyan]")

    md5_result = md5(text)
    sha_result = sha256(text)

    console.print(f"\n[bold cyan]MD5:[/bold cyan] {md5_result}")
    console.print(f"[bold cyan]SHA256:[/bold cyan] {sha_result}")

    report = f"TEXT: {text}\nMD5: {md5_result}\nSHA256: {sha_result}"
    file_saved = save_txt("hash_report", report)

    console.print(f"\n[bold green]Saved report:[/bold green] {file_saved}")


def main():
    ensure_reports_dir()
    show_legal_notice()

    while True:
        show_menu()
        choice = console.input("[bold yellow]Select an option: [/bold yellow]").strip()

        if choice == "1":
            option_ping_sweep()
        elif choice == "2":
            option_port_scan()
        elif choice == "3":
            option_web_check()
        elif choice == "4":
            option_robots_check()
        elif choice == "5":
            option_password_generate()
        elif choice == "6":
            option_password_strength()
        elif choice == "7":
            option_hash_generator()
        elif choice == "8":
            console.print("\n[bold green]Exiting... Stay ethical![/bold green]\n")
            break
        else:
            console.print("\n[bold red]Invalid option. Try again.[/bold red]")

        console.input("\n[bold cyan]Press ENTER to continue...[/bold cyan]")


if __name__ == "__main__":
    main()