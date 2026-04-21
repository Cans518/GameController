#!/usr/bin/env python3
"""Tkinter-based GameController monitor client.

Features:
- sends monitor registration requests to the GameController
- listens for true control messages on UDP/3838
- listens for forwarded status messages on UDP/3940
- displays live match state and recent robot status messages in a GUI

Usage:
    python ./scripts/monitor_listener_gui.py --gc-ip 10.0.0.2
"""

from __future__ import annotations

import argparse
import queue
import select
import socket
import struct
import threading
import time
import tkinter as tk
from tkinter import ttk


CONTROL_PORT = 3838
MONITOR_REQUEST_PORT = 3636
STATUS_FORWARD_PORT = 3940
MONITOR_REQUEST = b"RGTr" + bytes([0])
CONTROL_SIZE = 198
STATUS_SIZE = 32
FORWARDED_STATUS_SIZE = 4 + STATUS_SIZE
REGISTER_INTERVAL_SECONDS = 3.0
MAX_STATUS_ROWS = 200


GAME_PHASES = {
    0: "normal",
    1: "penalty_shootout",
    2: "extra_time",
    3: "timeout",
}

STATES = {
    0: "initial",
    1: "ready",
    2: "set",
    3: "playing",
    4: "finished",
}

SET_PLAYS = {
    0: "none",
    1: "direct_free_kick",
    2: "indirect_free_kick",
    3: "penalty_kick",
    4: "throw_in",
    5: "goal_kick",
    6: "corner_kick",
}

COLORS = {
    0: "blue",
    1: "red",
    2: "yellow",
    3: "black",
    4: "white",
    5: "green",
    6: "orange",
    7: "purple",
    8: "brown",
    9: "gray",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="GUI monitor for GameController traffic.")
    parser.add_argument("--gc-ip", required=True, help="GameController IPv4 address")
    parser.add_argument("--bind-ip", default="0.0.0.0", help="Local bind address")
    parser.add_argument(
        "--register-interval",
        type=float,
        default=REGISTER_INTERVAL_SECONDS,
        help="Seconds between repeated monitor requests",
    )
    return parser.parse_args()


def make_udp_socket(bind_ip: str, port: int) -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((bind_ip, port))
    sock.setblocking(False)
    return sock


def parse_robot_info(data: bytes, offset: int) -> dict[str, int]:
    penalty, secs_till_unpenalized, warnings, cautions = struct.unpack_from("<BBBB", data, offset)
    return {
        "penalty": penalty,
        "secs_till_unpenalized": secs_till_unpenalized,
        "warnings": warnings,
        "cautions": cautions,
    }


def parse_team_info(data: bytes, offset: int) -> dict[str, object]:
    (
        team_number,
        field_player_colour,
        goalkeeper_colour,
        goalkeeper,
        score,
        penalty_shot,
        single_shots,
        message_budget,
    ) = struct.unpack_from("<BBBBBBHH", data, offset)

    players = []
    for index in range(20):
        players.append(parse_robot_info(data, offset + 10 + index * 4))

    return {
        "team_number": team_number,
        "field_player_colour": field_player_colour,
        "goalkeeper_colour": goalkeeper_colour,
        "goalkeeper": goalkeeper,
        "score": score,
        "penalty_shot": penalty_shot,
        "single_shots": single_shots,
        "message_budget": message_budget,
        "players": players,
    }


def parse_control_message(data: bytes) -> dict[str, object]:
    if len(data) != CONTROL_SIZE:
        raise ValueError(f"unexpected control message length: {len(data)}")

    (
        header,
        version,
        packet_number,
        players_per_team,
        competition_type,
        stopped,
        game_phase,
        state,
        set_play,
        first_half,
        kicking_team,
        secs_remaining,
        secondary_time,
    ) = struct.unpack_from("<4sBBBBBBBBBBhh", data, 0)

    if header not in (b"RGme", b"RGTD"):
        raise ValueError(f"unexpected control header: {header!r}")
    if version != 19:
        raise ValueError(f"unexpected control version: {version}")

    return {
        "header": header.decode("ascii"),
        "version": version,
        "packet_number": packet_number,
        "players_per_team": players_per_team,
        "competition_type": competition_type,
        "stopped": bool(stopped),
        "game_phase": game_phase,
        "state": state,
        "set_play": set_play,
        "first_half": bool(first_half),
        "kicking_team": kicking_team,
        "secs_remaining": secs_remaining,
        "secondary_time": secondary_time,
        "teams": [
            parse_team_info(data, 18),
            parse_team_info(data, 108),
        ],
    }


def parse_status_message(data: bytes) -> dict[str, object]:
    if len(data) != STATUS_SIZE:
        raise ValueError(f"unexpected status message length: {len(data)}")

    header, version, player_num, team_num, fallen = struct.unpack_from("<4sBBBB", data, 0)
    if header != b"RGrt":
        raise ValueError(f"unexpected status header: {header!r}")
    if version != 4:
        raise ValueError(f"unexpected status version: {version}")

    pose_x, pose_y, pose_theta = struct.unpack_from("<fff", data, 8)
    (ball_age,) = struct.unpack_from("<f", data, 20)
    ball_x, ball_y = struct.unpack_from("<ff", data, 24)

    return {
        "player_num": player_num,
        "team_num": team_num,
        "fallen": bool(fallen),
        "pose": (pose_x, pose_y, pose_theta),
        "ball_age": ball_age,
        "ball": (ball_x, ball_y),
    }


def parse_forwarded_status(data: bytes) -> tuple[str, dict[str, object]]:
    if len(data) != FORWARDED_STATUS_SIZE:
        raise ValueError(f"unexpected forwarded status length: {len(data)}")
    source_ip = socket.inet_ntoa(data[:4])
    status = parse_status_message(data[4:])
    return source_ip, status


def color_name(value: int) -> str:
    return COLORS.get(value, f"unknown({value})")


def describe_control(message: dict[str, object]) -> dict[str, str]:
    teams = message["teams"]
    left = teams[0]
    right = teams[1]
    return {
        "header": message["header"],
        "packet": str(message["packet_number"]),
        "phase": GAME_PHASES.get(message["game_phase"], str(message["game_phase"])),
        "state": STATES.get(message["state"], str(message["state"])),
        "set_play": SET_PLAYS.get(message["set_play"], str(message["set_play"])),
        "stopped": "yes" if message["stopped"] else "no",
        "first_half": "yes" if message["first_half"] else "no",
        "kicking_team": str(message["kicking_team"]),
        "remaining": str(message["secs_remaining"]),
        "secondary": str(message["secondary_time"]),
        "left_team": str(left["team_number"]),
        "left_score": str(left["score"]),
        "left_fp": color_name(left["field_player_colour"]),
        "left_gk": color_name(left["goalkeeper_colour"]),
        "left_budget": str(left["message_budget"]),
        "right_team": str(right["team_number"]),
        "right_score": str(right["score"]),
        "right_fp": color_name(right["field_player_colour"]),
        "right_gk": color_name(right["goalkeeper_colour"]),
        "right_budget": str(right["message_budget"]),
    }


class MonitorWorker(threading.Thread):
    def __init__(
        self,
        gc_ip: str,
        bind_ip: str,
        register_interval: float,
        event_queue: "queue.Queue[tuple[str, object]]",
        stop_event: threading.Event,
    ) -> None:
        super().__init__(daemon=True)
        self.gc_ip = gc_ip
        self.bind_ip = bind_ip
        self.register_interval = register_interval
        self.event_queue = event_queue
        self.stop_event = stop_event

    def run(self) -> None:
        request_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        control_socket = make_udp_socket(self.bind_ip, CONTROL_PORT)
        status_socket = make_udp_socket(self.bind_ip, STATUS_FORWARD_PORT)

        last_register = 0.0
        self.event_queue.put(("info", f"listening on {self.bind_ip}:{CONTROL_PORT} and {self.bind_ip}:{STATUS_FORWARD_PORT}"))
        self.event_queue.put(("info", f"registering against {self.gc_ip}:{MONITOR_REQUEST_PORT}"))

        try:
            while not self.stop_event.is_set():
                now = time.time()
                if now - last_register >= self.register_interval:
                    request_socket.sendto(MONITOR_REQUEST, (self.gc_ip, MONITOR_REQUEST_PORT))
                    last_register = now
                    self.event_queue.put(("heartbeat", now))

                readable, _, _ = select.select([control_socket, status_socket], [], [], 0.5)
                for sock in readable:
                    data, _ = sock.recvfrom(4096)
                    try:
                        if sock is control_socket:
                            control = parse_control_message(data)
                            if control["header"] == "RGTD":
                                self.event_queue.put(("control", control))
                        else:
                            self.event_queue.put(("status", parse_forwarded_status(data)))
                    except Exception as exc:
                        self.event_queue.put(("warning", str(exc)))
        finally:
            request_socket.close()
            control_socket.close()
            status_socket.close()


class MonitorApp:
    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.root = tk.Tk()
        self.root.title("GameController Monitor")
        self.root.geometry("1180x760")

        self.event_queue: "queue.Queue[tuple[str, object]]" = queue.Queue()
        self.stop_event = threading.Event()
        self.worker = MonitorWorker(
            gc_ip=args.gc_ip,
            bind_ip=args.bind_ip,
            register_interval=args.register_interval,
            event_queue=self.event_queue,
            stop_event=self.stop_event,
        )

        self.status_var = tk.StringVar(value="Connecting...")
        self.last_register_var = tk.StringVar(value="-")
        self.control_vars = {
            "header": tk.StringVar(value="-"),
            "packet": tk.StringVar(value="-"),
            "phase": tk.StringVar(value="-"),
            "state": tk.StringVar(value="-"),
            "set_play": tk.StringVar(value="-"),
            "stopped": tk.StringVar(value="-"),
            "first_half": tk.StringVar(value="-"),
            "kicking_team": tk.StringVar(value="-"),
            "remaining": tk.StringVar(value="-"),
            "secondary": tk.StringVar(value="-"),
            "left_team": tk.StringVar(value="-"),
            "left_score": tk.StringVar(value="-"),
            "left_fp": tk.StringVar(value="-"),
            "left_gk": tk.StringVar(value="-"),
            "left_budget": tk.StringVar(value="-"),
            "right_team": tk.StringVar(value="-"),
            "right_score": tk.StringVar(value="-"),
            "right_fp": tk.StringVar(value="-"),
            "right_gk": tk.StringVar(value="-"),
            "right_budget": tk.StringVar(value="-"),
        }

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(2, weight=1)
        self.root.rowconfigure(3, weight=1)

        top = ttk.Frame(self.root, padding=12)
        top.grid(row=0, column=0, sticky="ew")
        top.columnconfigure(1, weight=1)
        ttk.Label(top, text="GameController IP:").grid(row=0, column=0, sticky="w")
        ttk.Label(top, text=self.args.gc_ip).grid(row=0, column=1, sticky="w")
        ttk.Label(top, text="Last Register:").grid(row=0, column=2, sticky="e")
        ttk.Label(top, textvariable=self.last_register_var).grid(row=0, column=3, sticky="w")
        ttk.Label(top, textvariable=self.status_var).grid(row=1, column=0, columnspan=4, sticky="w", pady=(8, 0))

        control = ttk.LabelFrame(self.root, text="True Control Message", padding=12)
        control.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 12))
        for index in range(5):
            control.columnconfigure(index * 2 + 1, weight=1)

        fields = [
            ("Header", "header"),
            ("Packet", "packet"),
            ("Phase", "phase"),
            ("State", "state"),
            ("Set Play", "set_play"),
            ("Stopped", "stopped"),
            ("First Half", "first_half"),
            ("Kicking Team", "kicking_team"),
            ("Remaining", "remaining"),
            ("Secondary", "secondary"),
        ]
        for idx, (label, key) in enumerate(fields):
            row = idx // 5
            col = (idx % 5) * 2
            ttk.Label(control, text=f"{label}:").grid(row=row, column=col, sticky="w", padx=(0, 6), pady=2)
            ttk.Label(control, textvariable=self.control_vars[key]).grid(row=row, column=col + 1, sticky="w", padx=(0, 18), pady=2)

        score = ttk.Frame(self.root, padding=(12, 0, 12, 12))
        score.grid(row=2, column=0, sticky="nsew")
        score.columnconfigure(0, weight=1)
        score.columnconfigure(1, weight=1)
        score.rowconfigure(0, weight=1)

        self._build_team_card(
            score,
            0,
            "Left Team",
            "left_team",
            "left_score",
            "left_fp",
            "left_gk",
            "left_budget",
        )
        self._build_team_card(
            score,
            1,
            "Right Team",
            "right_team",
            "right_score",
            "right_fp",
            "right_gk",
            "right_budget",
        )

        statuses = ttk.LabelFrame(self.root, text="Forwarded Robot Status", padding=12)
        statuses.grid(row=3, column=0, sticky="nsew", padx=12, pady=(0, 12))
        statuses.columnconfigure(0, weight=1)
        statuses.rowconfigure(0, weight=1)

        columns = ("time", "source", "team", "player", "fallen", "pose", "ball_age", "ball")
        self.status_tree = ttk.Treeview(statuses, columns=columns, show="headings", height=15)
        for column, width in (
            ("time", 90),
            ("source", 120),
            ("team", 60),
            ("player", 60),
            ("fallen", 70),
            ("pose", 260),
            ("ball_age", 80),
            ("ball", 180),
        ):
            self.status_tree.heading(column, text=column)
            self.status_tree.column(column, width=width, anchor="center")

        scrollbar = ttk.Scrollbar(statuses, orient="vertical", command=self.status_tree.yview)
        self.status_tree.configure(yscrollcommand=scrollbar.set)
        self.status_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def _build_team_card(
        self,
        parent: ttk.Frame,
        column: int,
        title: str,
        team_key: str,
        score_key: str,
        fp_key: str,
        gk_key: str,
        budget_key: str,
    ) -> None:
        frame = ttk.LabelFrame(parent, text=title, padding=12)
        frame.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 6, 6 if column == 0 else 0))
        frame.columnconfigure(1, weight=1)

        rows = [
            ("Team Number", team_key),
            ("Score", score_key),
            ("Field Player Color", fp_key),
            ("Goalkeeper Color", gk_key),
            ("Message Budget", budget_key),
        ]
        for row, (label, key) in enumerate(rows):
            ttk.Label(frame, text=f"{label}:").grid(row=row, column=0, sticky="w", padx=(0, 10), pady=2)
            ttk.Label(frame, textvariable=self.control_vars[key]).grid(row=row, column=1, sticky="w", pady=2)

    def start(self) -> None:
        self.worker.start()
        self.root.after(100, self.poll_events)
        self.root.mainloop()

    def poll_events(self) -> None:
        while True:
            try:
                kind, payload = self.event_queue.get_nowait()
            except queue.Empty:
                break

            if kind == "info":
                self.status_var.set(str(payload))
            elif kind == "warning":
                self.status_var.set(f"Warning: {payload}")
            elif kind == "heartbeat":
                self.last_register_var.set(time.strftime("%H:%M:%S", time.localtime(payload)))
            elif kind == "control":
                self.apply_control(payload)
            elif kind == "status":
                self.append_status(*payload)

        if not self.stop_event.is_set():
            self.root.after(100, self.poll_events)

    def apply_control(self, payload: dict[str, object]) -> None:
        summary = describe_control(payload)
        for key, value in summary.items():
            self.control_vars[key].set(value)
        self.status_var.set("Receiving monitor traffic")

    def append_status(self, source_ip: str, status: dict[str, object]) -> None:
        timestamp = time.strftime("%H:%M:%S")
        pose_x, pose_y, pose_theta = status["pose"]
        ball_x, ball_y = status["ball"]
        values = (
            timestamp,
            source_ip,
            status["team_num"],
            status["player_num"],
            int(status["fallen"]),
            f"({pose_x:.1f}, {pose_y:.1f}, {pose_theta:.3f})",
            f"{status['ball_age']:.2f}",
            f"({ball_x:.1f}, {ball_y:.1f})",
        )
        self.status_tree.insert("", 0, values=values)
        children = self.status_tree.get_children()
        if len(children) > MAX_STATUS_ROWS:
            for item in children[MAX_STATUS_ROWS:]:
                self.status_tree.delete(item)

    def on_close(self) -> None:
        self.stop_event.set()
        self.root.after(150, self.root.destroy)


def main() -> None:
    args = parse_args()
    app = MonitorApp(args)
    app.start()


if __name__ == "__main__":
    main()
