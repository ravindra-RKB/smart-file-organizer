import argparse
import sys
from organizer.logger import log, RICH_AVAILABLE
from organizer.sorter import organize_files, watch_directory
from organizer.duplicates import find_and_handle_duplicates
from organizer.undo import undo_last_operation

if RICH_AVAILABLE:
    from rich.console import Console
    from rich.table import Table

def print_summary_report(title: str, stats: dict):
    """
    Prints a cleanly formatted summary report using rich if available.
    """
    if RICH_AVAILABLE:
        console = Console()
        table = Table(title=f"Summary Report: {title}", show_header=True, header_style="bold magenta")
        table.add_column("Metric", style="dim", width=20)
        table.add_column("Count", justify="right")

        for key, value in stats.items():
            formatted_key = key.replace("_", " ").title()
            # Highlight errors in red
            style = "red" if key == "errors" and value > 0 else "green"
            table.add_row(formatted_key, str(value), style=style)
            
        console.print(table)
    else:
        print("\n" + "="*30)
        print(f" SUMMARY REPORT: {title}")
        print("="*30)
        for key, value in stats.items():
            print(f" {key.replace('_', ' ').title():<20} : {value}")
        print("="*30 + "\n")

def main():
    parser = argparse.ArgumentParser(
        description="Smart File Organizer CLI Tool (Advanced)",
        epilog="Examples:\n"
               "  python main.py organize --path ./test --dry-run --rename\n"
               "  python main.py organize --path ./test --watch\n"
               "  python main.py duplicates --path ./test --action move\n"
               "  python main.py undo",
        formatter_class=argparse.RawTextHelpFormatter
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands", required=True)

    # 'organize' command
    parser_org = subparsers.add_parser("organize", help="Organize files based on rules")
    parser_org.add_argument("--path", required=True, help="Directory to organize")
    parser_org.add_argument("--config", default="config/rules.json", help="Path to rules.json")
    parser_org.add_argument("--dry-run", action="store_true", help="Print actions without moving files")
    parser_org.add_argument("--rename", action="store_true", help="Smart rename files using timestamps")
    parser_org.add_argument("--watch", action="store_true", help="Continuously monitor and organize directory")

    # 'duplicates' command
    parser_dup = subparsers.add_parser("duplicates", help="Find or move duplicate files")
    parser_dup.add_argument("--path", required=True, help="Directory to scan for duplicates")
    parser_dup.add_argument("--action", choices=["print", "move"], default="print", 
                            help="What to do with duplicates (default: print)")
    parser_dup.add_argument("--dry-run", action="store_true", help="Print actions without moving files")

    # 'undo' command
    parser_undo = subparsers.add_parser("undo", help="Revert the last organization operation")
    parser_undo.add_argument("--dry-run", action="store_true", help="Print actions without reverting files")

    args = parser.parse_args()

    try:
        if args.command == "organize":
            if args.watch:
                # In watch mode, it loops infinitely until interrupted
                watch_directory(target_dir=args.path, config_path=args.config, rename=args.rename)
            else:
                stats = organize_files(target_dir=args.path, config_path=args.config, dry_run=args.dry_run, rename=args.rename)
                print_summary_report("File Organization", stats)
        
        elif args.command == "duplicates":
            stats = find_and_handle_duplicates(target_dir=args.path, action=args.action, dry_run=args.dry_run)
            print_summary_report("Duplicate Detection", stats)
            
        elif args.command == "undo":
            # undo doesn't currently return stats, but runs successfully or fails via logs
            undo_last_operation(dry_run=args.dry_run)
            
    except KeyboardInterrupt:
        log.info("Process interrupted by user.")
        sys.exit(1)
    except Exception as e:
        log.error(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
