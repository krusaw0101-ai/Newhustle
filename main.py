import argparse
from common import setup_logging

def main():
    setup_logging()
    parser = argparse.ArgumentParser(description="Miniature Worlds Studio")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("ideas"); p.add_argument("--count", type=int, default=2)
    p = sub.add_parser("images"); p.add_argument("--limit", type=int, default=2)
    p = sub.add_parser("approve"); p.add_argument("--id", required=True)
    p = sub.add_parser("reject"); p.add_argument("--id", required=True)
    p = sub.add_parser("videos"); p.add_argument("--limit", type=int, default=2)
    p = sub.add_parser("upload"); p.add_argument("--limit", type=int, default=2)
    sub.add_parser("list")
    args = parser.parse_args()

    if args.cmd == "ideas":
        from idea_engine.generate_ideas import generate
        generate(args.count)
    elif args.cmd == "images":
        from image_engine.generate_reference import generate_pending
        generate_pending(args.limit)
    elif args.cmd in ("approve", "reject"):
        from image_engine.approval import set_approval
        item = set_approval(args.id, "approved" if args.cmd == "approve" else "rejected")
        print(item["id"], item["approval"])
    elif args.cmd == "videos":
        from video_engine.generate_video import generate_approved
        from editing.render_final import render_all
        generate_approved(args.limit)
        render_all()
    elif args.cmd == "upload":
        from publishing.youtube_upload import upload_ready
        upload_ready(args.limit)
    elif args.cmd == "list":
        from analytics.report import report
        report()

if __name__ == "__main__":
    main()
