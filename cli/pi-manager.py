#!/usr/bin/env python3
import socket, sys, argparse
# the following depends on the shared folder and needs to be
# coppied into manager and commandline. 
from socket_communication import SOCKET_PATH, write_message, read_message

RED, GREEN, YELLOW, RESET = "\033[31m", "\033[32m", "\033[33m", "\033[0m"

def positive_int(s: str) -> int:
    v = int(s)
    if v<=0:
        raise argparse.ArgumentTypeError("timer must be positive number of seconds")
    return v

def command_parse():
    parser = argparse.ArgumentParser(prog="pi-manager"
        ,description="CLI to interact with custom deployment and management Tool of Dockers"
    )
    domain = parser.add_subparsers(dest="domain")
    project = domain.add_parser("project"
        ,aliases=["p"]
        ,help="Controls the projects/git repositories running on the PI"
    )
    network = domain.add_parser("network"
        ,aliases=["n","net"]
        ,help="Controls traefik, Router on a Stick, tailscale, ..."
    )
    system = domain.add_parser("system"
            ,aliases=["s","sys"]
            ,help="Controls the Hardware side like stats, backups and notifcation"
        )
    
    # service domain
    project_command = project.add_subparsers(dest="command")
    # list
    list_cmd = project_command.add_parser("list", help="list all builds")
    list_cmd.add_argument("-f","--filter", choices=["awake","sleep","down"], help="filter the list, depending on given option")
    # status
    project_status = project_command.add_parser("status", help="show status of project")
    project_status.add_argument("target", help="project name")
    # build
    build = project_command.add_parser("build", help="enqueue build + start project")
    build.add_argument("target", help="project name")
    # start
    start = project_command.add_parser("start", help="start up project")
    start.add_argument("target", help="project name")
    # stop
    stop = project_command.add_parser("stop", help="stop running project")
    stop.add_argument("target", help="project name")
    # sleep
    sleep = project_command.add_parser("sleep", help="let project sleep (i.e. still in memory)")
    sleep.add_argument("target", help="project name")
    sleep.add_argument("-t","--timer", type=positive_int, help="sets the timer to x seconds till sleep")
    # wake
    wake = project_command.add_parser("wake", help="let project wake (only if put to sleep)")
    wake.add_argument("target", help="project name")

    # system domain
    system_command= system.add_subparsers(dest="command")
    # status
    system_status = system_command.add_parser("status", help="gives the status of the PI-Manager")

    # network domain

    return parser

def build_payload(args) -> dict:
    DOMAIN_ALIASES = {"p": "project", "s": "system", "sys": "system", "n": "network", "net":"network"}

    domain = DOMAIN_ALIASES.get(args.domain, args.domain)
    cargo = {"domain": domain, "command": args.command}

    ROUTING_KEYS = ["domain","command"] # sort out the routing/selecting Part of the command.
    cargo["payload"] = {
        k: v for k, v in vars(args).items() 
        if k not in ROUTING_KEYS and v
    }

    return cargo

def socket_transaction(payload):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.connect(SOCKET_PATH)
        # Send
        write_message(client,payload)
        # Recive
        return read_message(client)
            
def message_renderer(response_dict):
    print(f"Recieved: {response_dict}")

def main(argv=None) -> int:
    parser = command_parse()
    args = parser.parse_args(argv)

    if args.domain is None:
        args.domain, args.command = "project", "status"
    elif args.command is None:
        args.command = "status"

    payload = build_payload(args)

    try:
        response = socket_transaction(payload)
    except (ConnectionRefusedError, FileNotFoundError):
        print(f"{RED}ERROR: daemon not reachable{RESET}", file=sys.stderr)
        return 3
    except socket.timeout:
        print(f"{RED}ERROR: daemon did not respond{RESET}", file=sys.stderr)
        return 4
    except (OSError, ValueError) as e:
        print(f"{RED}ERROR: protocol failure: {e}{RESET}", file=sys.stderr)
        return 5

    message_renderer(response)
    return 0 if response.get("ok") else 1

if __name__ == "__main__":
    sys.exit(main())