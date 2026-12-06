#!/usr/bin/env python3
"""
Wealth Empire Tycoon (Python Edition)
A standalone terminal game with 18 unlockable career/wealth tiers,
click-work, automated passive income, managers, and a live stock market.
Uses only Python's built-in standard library (no external installs needed).
"""

import json
import os
import random
import sys
import time

SAVE_FILE = "wealth_empire_save.json"

TIERS = [
    {"id": 1, "name": "Lemonade Stand", "category": "Entry Job", "base_cost": 15, "income": 1.0, "manager_cost": 100, "manager": "Neighborhood Kid"},
    {"id": 2, "name": "Lawn Mowing Crew", "category": "Entry Job", "base_cost": 85, "income": 4.5, "manager_cost": 550, "manager": "Summer Foreman"},
    {"id": 3, "name": "Fast Food Shift", "category": "Entry Job", "base_cost": 420, "income": 18.0, "manager_cost": 2500, "manager": "Shift Supervisor"},
    {"id": 4, "name": "Unpaid Interns", "category": "Free Labor", "base_cost": 1800, "income": 65.0, "manager_cost": 11000, "manager": "HR Coordinator"},
    {"id": 5, "name": "Volunteer Street Team", "category": "Free Labor", "base_cost": 7500, "income": 240.0, "manager_cost": 45000, "manager": "Campus Ambassador"},
    {"id": 6, "name": "Crowd-Sourced Beta Testers", "category": "Free Labor", "base_cost": 32000, "income": 920.0, "manager_cost": 190000, "manager": "Community Mod"},
    {"id": 7, "name": "Dropshipping Store", "category": "Side Hustle", "base_cost": 140000, "income": 3600.0, "manager_cost": 850000, "manager": "Ad Specialist"},
    {"id": 8, "name": "Sneaker Resell Bot", "category": "Side Hustle", "base_cost": 600000, "income": 14500.0, "manager_cost": 3600000, "manager": "Proxy Engineer"},
    {"id": 9, "name": "Viral Content Studio", "category": "Side Hustle", "base_cost": 2500000, "income": 58000.0, "manager_cost": 15000000, "manager": "Channel Producer"},
    {"id": 10, "name": "Penny Stock Desk", "category": "Stock Market", "base_cost": 11000000, "income": 230000.0, "manager_cost": 65000000, "manager": "Day Trader"},
    {"id": 11, "name": "Options Trading Floor", "category": "Stock Market", "base_cost": 48000000, "income": 950000.0, "manager_cost": 280000000, "manager": "Quant Analyst"},
    {"id": 12, "name": "Algorithmic Hedge Fund", "category": "Stock Market", "base_cost": 210000000, "income": 3900000.0, "manager_cost": 1200000000, "manager": "Fund Director"},
    {"id": 13, "name": "Rental Duplex Empire", "category": "Real Estate", "base_cost": 920000000, "income": 16000000.0, "manager_cost": 5500000000, "manager": "Property Manager"},
    {"id": 14, "name": "Downtown Skyscraper", "category": "Real Estate", "base_cost": 4000000000, "income": 68000000.0, "manager_cost": 24000000000, "manager": "Leasing VP"},
    {"id": 15, "name": "AI Tech Unicorn", "category": "Tech & VC", "base_cost": 18000000000, "income": 290000000.0, "manager_cost": 105000000000, "manager": "Startup CTO"},
    {"id": 16, "name": "Global Venture Firm", "category": "Tech & VC", "base_cost": 80000000000, "income": 1250000000.0, "manager_cost": 480000000000, "manager": "Managing Partner"},
    {"id": 17, "name": "Mega-Corp Conglomerate", "category": "Global Power", "base_cost": 360000000000, "income": 5400000000.0, "manager_cost": 2100000000000, "manager": "Board Chairman"},
    {"id": 18, "name": "Asteroid Mining Fleet", "category": "Space Empire", "base_cost": 1600000000000, "income": 24000000000.0, "manager_cost": 9500000000000, "manager": "Orbital Commander"},
]

INITIAL_STOCKS = {
    "BLOX": {"name": "BlockCraft Systems", "price": 25.0, "volatility": 0.12},
    "SMASH": {"name": "Arena Interactive", "price": 80.0, "volatility": 0.16},
    "NANO": {"name": "Quantum Chips Inc.", "price": 240.0, "volatility": 0.22},
    "ASTRO": {"name": "Orbital Freight Co.", "price": 750.0, "volatility": 0.28},
}


def fmt_money(val):
    if val < 1000:
        return f"${val:,.2f}"
    suffixes = ["", "K", "M", "B", "T", "Qa", "Qi"]
    idx = 0
    while abs(val) >= 1000 and idx < len(suffixes) - 1:
        val /= 1000.0
        idx += 1
    return f"${val:,.2f}{suffixes[idx]}"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


class WealthEmpireGame:
    def __init__(self):
        self.cash = 15.0
        self.total_earned = 15.0
        self.click_level = 1
        self.owned = {t["id"]: 0 for t in TIERS}
        self.managers = {t["id"]: False for t in TIERS}
        self.stocks = {
            sym: {
                "name": data["name"],
                "price": data["price"],
                "volatility": data["volatility"],
                "shares": 0,
                "avg_cost": 0.0,
                "history": [data["price"]],
            }
            for sym, data in INITIAL_STOCKS.items()
        }
        self.last_tick = time.time()
        self.last_stock_tick = time.time()
        self.message = "Welcome to Wealth Empire Tycoon! Press Enter to work or pick an action."

    def get_click_value(self):
        return (1.0 * (1.6 ** (self.click_level - 1))) + (self.get_passive_rate() * 0.05)

    def get_click_upgrade_cost(self):
        return 25.0 * (2.3 ** (self.click_level - 1))

    def get_tier_cost(self, tier):
        count = self.owned[tier["id"]]
        return tier["base_cost"] * (1.15 ** count)

    def get_passive_rate(self):
        total = 0.0
        for tier in TIERS:
            tid = tier["id"]
            if self.owned[tid] > 0:
                mult = 2.0 if self.managers[tid] else 1.0
                total += self.owned[tid] * tier["income"] * mult
        return total

    def get_unlocked_level(self):
        highest = 1
        for tier in TIERS:
            if self.owned[tier["id"]] > 0:
                highest = max(highest, tier["id"])
        if highest < len(TIERS) and self.total_earned >= TIERS[highest]["base_cost"] * 0.5:
            highest += 1
        return highest

    def update_simulation(self):
        now = time.time()
        elapsed = now - self.last_tick
        if elapsed > 0:
            earned = self.get_passive_rate() * elapsed
            self.cash += earned
            self.total_earned += earned
            self.last_tick = now

        if now - self.last_stock_tick >= 4.0:
            steps = int((now - self.last_stock_tick) // 4.0)
            for _ in range(min(steps, 15)):
                for sym, s in self.stocks.items():
                    change = random.uniform(-s["volatility"], s["volatility"] * 1.05)
                    s["price"] = max(1.0, round(s["price"] * (1.0 + change), 2))
                    s["history"].append(s["price"])
                    if len(s["history"]) > 8:
                        s["history"].pop(0)
            self.last_stock_tick = now

    def work(self):
        gain = self.get_click_value()
        self.cash += gain
        self.total_earned += gain
        self.message = f"Worked a hustle and earned +{fmt_money(gain)}!"

    def upgrade_work(self):
        cost = self.get_click_upgrade_cost()
        if self.cash >= cost:
            self.cash -= cost
            self.click_level += 1
            self.message = f"Upgraded Hustle Skill to Lv.{self.click_level}!"
        else:
            self.message = f"Not enough cash! Need {fmt_money(cost)} to upgrade Hustle Skill."

    def buy_tier(self, tier_id, qty=1):
        tier = next((t for t in TIERS if t["id"] == tier_id), None)
        if not tier:
            self.message = "Invalid tier number."
            return
        if tier_id > self.get_unlocked_level():
            self.message = f"Level {tier_id} ({tier['name']}) is locked! Earn more wealth first."
            return

        bought = 0
        for _ in range(qty):
            cost = self.get_tier_cost(tier)
            if self.cash >= cost:
                self.cash -= cost
                self.owned[tier_id] += 1
                bought += 1
            else:
                break

        if bought > 0:
            self.message = f"Purchased {bought}x {tier['name']} (Total: {self.owned[tier_id]})!"
        else:
            self.message = f"Need {fmt_money(self.get_tier_cost(tier))} to buy {tier['name']}."

    def hire_manager(self, tier_id):
        tier = next((t for t in TIERS if t["id"] == tier_id), None)
        if not tier:
            self.message = "Invalid tier number."
            return
        if self.managers[tier_id]:
            self.message = f"{tier['manager']} is already hired!"
            return
        if self.owned[tier_id] == 0:
            self.message = f"Buy at least 1 {tier['name']} before hiring {tier['manager']}."
            return
        cost = tier["manager_cost"]
        if self.cash >= cost:
            self.cash -= cost
            self.managers[tier_id] = True
            self.message = f"Hired {tier['manager']}! {tier['name']} income is now 2x!"
        else:
            self.message = f"Need {fmt_money(cost)} to hire {tier['manager']}."

    def trade_stock(self, action, sym, amount_str):
        sym = sym.upper()
        if sym not in self.stocks:
            self.message = f"Unknown ticker '{sym}'. Available: {', '.join(self.stocks.keys())}"
            return
        stock = self.stocks[sym]
        price = stock["price"]

        if action == "buy":
            if amount_str.lower() == "max":
                shares = int(self.cash // price)
            else:
                try:
                    shares = int(amount_str)
                except ValueError:
                    self.message = "Enter a whole number of shares or 'max'."
                    return
            if shares <= 0:
                self.message = "Cannot buy 0 shares."
                return
            total_cost = shares * price
            if self.cash >= total_cost:
                prev_total = stock["shares"] * stock["avg_cost"]
                stock["shares"] += shares
                stock["avg_cost"] = (prev_total + total_cost) / stock["shares"]
                self.cash -= total_cost
                self.message = f"Bought {shares} shares of {sym} @ {fmt_money(price)} ({fmt_money(total_cost)})."
            else:
                self.message = f"Need {fmt_money(total_cost)} for {shares} shares of {sym}."

        elif action == "sell":
            if amount_str.lower() == "all":
                shares = stock["shares"]
            else:
                try:
                    shares = int(amount_str)
                except ValueError:
                    self.message = "Enter a whole number of shares or 'all'."
                    return
            if shares <= 0 or shares > stock["shares"]:
                self.message = f"You only own {stock['shares']} shares of {sym}."
                return
            payout = shares * price
            stock["shares"] -= shares
            if stock["shares"] == 0:
                stock["avg_cost"] = 0.0
            self.cash += payout
            self.message = f"Sold {shares} shares of {sym} @ {fmt_money(price)} for +{fmt_money(payout)}!"

    def save_game(self):
        data = {
            "cash": self.cash,
            "total_earned": self.total_earned,
            "click_level": self.click_level,
            "owned": self.owned,
            "managers": self.managers,
            "stocks": self.stocks,
            "saved_at": time.time(),
        }
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            self.message = f"Progress saved to {SAVE_FILE}!"
        except OSError as e:
            self.message = f"Could not save file: {e}"

    def load_game(self):
        if not os.path.exists(SAVE_FILE):
            self.message = "No save file found yet."
            return
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.cash = float(data.get("cash", 15.0))
            self.total_earned = float(data.get("total_earned", 15.0))
            self.click_level = int(data.get("click_level", 1))
            for k, v in data.get("owned", {}).items():
                self.owned[int(k)] = int(v)
            for k, v in data.get("managers", {}).items():
                self.managers[int(k)] = bool(v)
            for sym, sdata in data.get("stocks", {}).items():
                if sym in self.stocks:
                    self.stocks[sym].update(sdata)
            self.last_tick = time.time()
            self.message = "Save file loaded successfully!"
        except (OSError, ValueError, KeyError) as e:
            self.message = f"Error loading save: {e}"

    def render_dashboard(self):
        clear_screen()
        passive = self.get_passive_rate()
        unlocked = self.get_unlocked_level()
        print("=" * 78)
        print("  WEALTH EMPIRE TYCOON  |  18-Level Career, Free Labor & Stock Simulator")
        print("=" * 78)
        print(
            f"  Cash: {fmt_money(self.cash):<16} | Passive: {fmt_money(passive)}/sec   | Unlocked: Lv.{unlocked}/18"
        )
        print(
            f"  Work Value: {fmt_money(self.get_click_value()):<10} | Hustle Lv.{self.click_level:<3} (Upgrade: {fmt_money(self.get_click_upgrade_cost())})"
        )
        print("-" * 78)
        print(f"  > {self.message}")
        print("-" * 78)
        print(f"  {'LV':<3} {'VENTURE / TIER':<27} {'CATEGORY':<13} {'OWNED':<6} {'INCOME/S':<12} {'NEXT COST'}")
        print("-" * 78)

        for tier in TIERS:
            tid = tier["id"]
            if tid > unlocked:
                print(f"  {tid:<3} {'[LOCKED]':<27} {tier['category']:<13} {'-':<6} {'-':<12} Reach {fmt_money(tier['base_cost'] * 0.5)}")
                break
            count = self.owned[tid]
            mult = 2.0 if self.managers[tid] else 1.0
            inc = count * tier["income"] * mult
            mgr_tag = " [2x]" if self.managers[tid] else ""
            name_str = f"{tier['name']}{mgr_tag}"
            print(
                f"  {tid:<3} {name_str:<27} {tier['category']:<13} {count:<6} {fmt_money(inc):<12} {fmt_money(self.get_tier_cost(tier))}"
            )

        print("-" * 78)
        print("  LIVE STOCK TICKER (Updates every 4s | type 'stocks' to trade):")
        ticker_parts = []
        for sym, s in self.stocks.items():
            prev = s["history"][-2] if len(s["history"]) >= 2 else s["price"]
            arrow = "^" if s["price"] > prev else ("v" if s["price"] < prev else "=")
            ticker_parts.append(f"{sym}: {fmt_money(s['price'])}({arrow}) [{s['shares']} sh]")
        print("  " + "  |  ".join(ticker_parts))
        print("=" * 78)
        print("  COMMANDS:")
        print("   [Enter] Work/Hustle   | u : Upgrade Work       | b <lv> [qty] : Buy Venture")
        print("   m <lv>  : Hire Manager| stocks : Stock Market  | save / load  | q : Quit")
        print("=" * 78)

    def stock_menu(self):
        while True:
            self.update_simulation()
            clear_screen()
            print("=" * 78)
            print("  WALL STREET & VENTURE EXCHANGE")
            print(f"  Available Cash: {fmt_money(self.cash)}")
            print("-" * 78)
            print(f"  > {self.message}")
            print("-" * 78)
            print(f"  {'TICKER':<8} {'COMPANY':<22} {'PRICE':<12} {'OWNED':<8} {'AVG COST':<12} {'P/L'}")
            print("-" * 78)
            for sym, s in self.stocks.items():
                pl = (s["price"] - s["avg_cost"]) * s["shares"] if s["shares"] > 0 else 0.0
                pl_str = f"{'+' if pl >= 0 else ''}{fmt_money(pl)}"
                print(
                    f"  {sym:<8} {s['name']:<22} {fmt_money(s['price']):<12} {s['shares']:<8} {fmt_money(s['avg_cost']):<12} {pl_str}"
                )
            print("=" * 78)
            print("  Commands: buy <TICKER> <qty|max> | sell <TICKER> <qty|all> | back")
            cmd = input("  Market > ").strip().split()
            if not cmd:
                continue
            action = cmd[0].lower()
            if action in ("back", "b", "exit", "q"):
                self.message = "Returned to Empire Dashboard."
                break
            elif action in ("buy", "sell") and len(cmd) >= 3:
                self.trade_stock(action, cmd[1], cmd[2])
            else:
                self.message = "Usage: buy BLOX 10  |  buy NANO max  |  sell BLOX all  |  back"

    def run(self):
        if os.path.exists(SAVE_FILE):
            self.load_game()
        while True:
            self.update_simulation()
            self.render_dashboard()
            try:
                raw = input("  Action > ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting Wealth Empire Tycoon.")
                break

            if raw == "":
                self.work()
                continue

            parts = raw.split()
            cmd = parts[0].lower()

            if cmd in ("q", "quit", "exit"):
                self.save_game()
                print("Progress saved. Thanks for playing Wealth Empire Tycoon!")
                break
            elif cmd in ("w", "work"):
                self.work()
            elif cmd in ("u", "upgrade"):
                self.upgrade_work()
            elif cmd in ("b", "buy") and len(parts) >= 2:
                try:
                    tid = int(parts[1])
                    qty = int(parts[2]) if len(parts) >= 3 else 1
                    self.buy_tier(tid, max(1, qty))
                except ValueError:
                    self.message = "Usage: b <level_number> [quantity]  (example: b 1 5)"
            elif cmd in ("m", "mgr", "manager") and len(parts) >= 2:
                try:
                    tid = int(parts[1])
                    self.hire_manager(tid)
                except ValueError:
                    self.message = "Usage: m <level_number>  (example: m 1)"
            elif cmd in ("s", "stock", "stocks", "market"):
                self.stock_menu()
            elif cmd == "save":
                self.save_game()
            elif cmd == "load":
                self.load_game()
            else:
                self.message = "Unknown command. Press Enter to work, or type: b 1, u, m 1, stocks, save, q"


if __name__ == "__main__":
    game = WealthEmpireGame()
    game.run()
