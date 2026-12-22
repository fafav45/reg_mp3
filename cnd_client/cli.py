"""Command-line interface (CLI) for the CND REST API client."""

import argparse
import json
import sys
from typing import Optional

from .client import CNDClient
from .config import CNDConfig
from .exceptions import CNDError


def _print_json(data: any):
    print(json.dumps(data, indent=2, ensure_ascii=False, default=str))


def main(args: Optional[list] = None):
    parser = argparse.ArgumentParser(
        prog="cnd-client",
        description="CLI tool to interact with the CND Rest API (inscriptions-lr-1.cnd.info)",
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help="Base URL for the API (default from .env or https://inscriptions-lr-1.cnd.info/api/v6)",
    )
    parser.add_argument(
        "-u", "--username",
        default=None,
        help="Username for authentication",
    )
    parser.add_argument(
        "-p", "--password",
        default=None,
        help="Password for authentication",
    )
    parser.add_argument(
        "-t", "--token",
        default=None,
        help="Existing JWT Bearer token",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Command: ping / info
    subparsers.add_parser("ping", help="Check API status and fetch follow-up tool version")

    # Command: login
    subparsers.add_parser("login", help="Authenticate with username & password and print token")

    # Command: dashboard
    subparsers.add_parser("dashboard", help="Get contest dashboard metrics")

    # Command: schools
    subparsers.add_parser("schools", help="List schools")

    # Command: teachers
    subparsers.add_parser("teachers", help="List dance teachers")

    # Command: students
    sub_students = subparsers.add_parser("students", help="List students")
    sub_students.add_argument("--start-date", help="Filter by start date (YYYY-MM-DD)")

    # Command: entries
    sub_entries = subparsers.add_parser("entries", help="List contest entries")
    sub_entries.add_argument("--type", choices=["all", "individuals", "duets", "groups"], default="all")
    sub_entries.add_argument("--teacher-id", help="Filter by teacher ID")
    sub_entries.add_argument("--student-id", help="Filter by student ID")

    # Command: params
    subparsers.add_parser("params", help="List contest parameters")

    # Command: download
    sub_download = subparsers.add_parser("download", help="Download a file by ID")
    sub_download.add_argument("file_id", help="File ID to download")
    sub_download.add_argument("-o", "--output", required=True, help="Output destination file path")

    parsed_args = parser.parse_args(args)

    if not parsed_args.command:
        parser.print_help()
        sys.exit(0)

    client = CNDClient(
        base_url=parsed_args.base_url,
        username=parsed_args.username,
        password=parsed_args.password,
        token=parsed_args.token,
    )

    try:
        if parsed_args.command == "ping":
            tool = client.get_followup_tool_version()
            print("Successfully reached CND API!")
            _print_json(tool.model_dump())

        elif parsed_args.command == "login":
            res = client.login()
            print("Login successful! Token:", client.token)
            _print_json(res)

        elif parsed_args.command == "dashboard":
            _ensure_auth(client)
            dash = client.get_dashboard()
            _print_json(dash.model_dump())

        elif parsed_args.command == "schools":
            _ensure_auth(client)
            schools = client.get_schools()
            _print_json([s.model_dump() for s in schools])

        elif parsed_args.command == "teachers":
            _ensure_auth(client)
            teachers = client.get_teachers()
            _print_json([t.model_dump() for t in teachers])

        elif parsed_args.command == "students":
            _ensure_auth(client)
            students = client.get_students(start_date=parsed_args.start_date)
            _print_json([s.model_dump() for s in students])

        elif parsed_args.command == "entries":
            _ensure_auth(client)
            etype = parsed_args.type
            if etype == "duets":
                items = client.get_duets(teacher_id=parsed_args.teacher_id, student_id=parsed_args.student_id)
            elif etype == "individuals":
                items = client.get_individuals(teacher_id=parsed_args.teacher_id, student_id=parsed_args.student_id)
            elif etype == "groups":
                items = client.get_groups(teacher_id=parsed_args.teacher_id, student_id=parsed_args.student_id)
            else:
                items = client.get_entries(teacher_id=parsed_args.teacher_id, student_id=parsed_args.student_id)
            _print_json([i.model_dump() for i in items])

        elif parsed_args.command == "params":
            _ensure_auth(client)
            params = client.get_params()
            _print_json([p.model_dump() for p in params])

        elif parsed_args.command == "download":
            _ensure_auth(client)
            client.download_file(parsed_args.file_id, parsed_args.output)
            print(f"File saved to {parsed_args.output}")

    except CNDError as e:
        print(f"Error ({type(e).__name__}): {e}", file=sys.stderr)
        sys.exit(1)


def _ensure_auth(client: CNDClient):
    if not client.token and client.username and client.password:
        client.login()


if __name__ == "__main__":
    main()
