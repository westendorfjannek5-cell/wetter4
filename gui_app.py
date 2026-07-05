import tkinter as tk
from tkinter import ttk, messagebox

from config import GEMINI_API_KEY
from gemini import GeminiError, generate_chat_reply
from icons import weather_icon, weather_text
from location import LocationError, get_coordinates
from weather import WeatherError, get_daily_forecast_list, get_weather


class WeatherAIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Neon Weather AI")
        self.root.geometry("1220x780")
        self.root.minsize(1080, 720)
        self.root.configure(bg="#030711")
        self.root.option_add("*Font", "Arial 10")

        self.current_city = "Berlin"
        self.current_display_name = None
        self.current_weather = None
        self.current_today = None
        self.current_days = []

        self._setup_style()
        self._create_menu()
        self._build_ui()
        self._load_default_city()

    def _setup_style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background="#030711")
        style.configure("Card.TFrame", background="#0b1220", relief="flat")
        style.configure("TLabel", background="#030711", foreground="#e6f7ff")
        style.configure("Title.TLabel", background="#030711", foreground="#6ef7ff", font=("Arial", 22, "bold"))
        style.configure("Muted.TLabel", background="#030711", foreground="#7d8ca7", font=("Arial", 10))
        style.configure("Accent.TLabel", background="#0b1220", foreground="#ff4fd8", font=("Arial", 12, "bold"))
        style.configure("Value.TLabel", background="#0b1220", foreground="#f8fafc", font=("Arial", 11))
        style.configure("Cyber.Treeview", background="#040816", fieldbackground="#040816", foreground="#f8fafc")
        style.map("Cyber.Treeview", background=[("selected", "#14f195")], foreground=[("selected", "#03111d")])
        style.configure("Cyber.Treeview.Heading", background="#0b1220", foreground="#6ef7ff", relief="flat")
        style.map("Cyber.Treeview.Heading", background=[("active", "#14213d")])

    def _create_menu(self):
        menu_bar = tk.Menu(self.root, bg="#0b1220", fg="#e6f7ff", activebackground="#14f195", activeforeground="#03111d")
        file_menu = tk.Menu(menu_bar, tearoff=False, bg="#0b1220", fg="#e6f7ff")
        file_menu.add_command(label="Neue Stadt", accelerator="Ctrl+N", command=self.focus_city)
        file_menu.add_separator()
        file_menu.add_command(label="Beenden", command=self.root.destroy)
        menu_bar.add_cascade(label="Datei", menu=file_menu)

        help_menu = tk.Menu(menu_bar, tearoff=False, bg="#0b1220", fg="#e6f7ff")
        help_menu.add_command(label="Über", command=self.show_about)
        menu_bar.add_cascade(label="Hilfe", menu=help_menu)

        self.root.config(menu=menu_bar)
        self.root.bind("<Control-n>", lambda event: self.focus_city())

    def _create_button(self, parent, text, command):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg="#0d1b2a",
            fg="#6ef7ff",
            activebackground="#14f195",
            activeforeground="#03111d",
            bd=0,
            padx=16,
            pady=8,
            relief="flat",
            highlightthickness=1,
            highlightbackground="#14f195",
            highlightcolor="#14f195",
            cursor="hand2",
            font=("Arial", 10, "bold"),
        )
        btn.bind("<Enter>", lambda event, b=btn: b.configure(bg="#14f195", fg="#03111d"))
        btn.bind("<Leave>", lambda event, b=btn: b.configure(bg="#0d1b2a", fg="#6ef7ff"))
        return btn

    def _build_ui(self):
        outer = tk.Frame(self.root, bg="#030711", padx=22, pady=22)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer, bg="#030711")
        header.pack(fill="x", pady=(0, 18))

        tk.Label(header, text="🌐 Neon Weather AI", bg="#030711", fg="#6ef7ff", font=("Arial", 24, "bold")).pack(anchor="w")
        tk.Label(
            header,
            text="Cyberpunk-Wetterstudio mit KI-Chat und klaren, modernen Buttons",
            bg="#030711",
            fg="#7d8ca7",
            font=("Arial", 10),
        ).pack(anchor="w", pady=(4, 0))

        search_frame = tk.Frame(outer, bg="#030711")
        search_frame.pack(fill="x", pady=(0, 16))

        self.city_var = tk.StringVar(value=self.current_city)
        self.city_entry = tk.Entry(
            search_frame,
            textvariable=self.city_var,
            width=40,
            bg="#040816",
            fg="#f8fafc",
            insertbackground="#6ef7ff",
            relief="flat",
            bd=1,
            highlightthickness=1,
            highlightbackground="#14f195",
            highlightcolor="#14f195",
        )
        self.city_entry.pack(side="left", padx=(0, 10))
        self.city_entry.bind("<Return>", lambda event: self.search_weather())

        self._create_button(search_frame, "Wetter abrufen", self.search_weather).pack(side="left")

        self.status_var = tk.StringVar(value="Bereit")
        tk.Label(search_frame, textvariable=self.status_var, bg="#030711", fg="#7d8ca7", font=("Segoe UI", 10)).pack(side="left", padx=(16, 0))

        content = tk.Frame(outer, bg="#030711")
        content.pack(fill="both", expand=True)

        left = tk.Frame(content, bg="#030711", padx=10)
        left.pack(side="left", fill="both", expand=True)

        self.weather_card = tk.Frame(left, bg="#0b1220", padx=18, pady=18, highlightthickness=1, highlightbackground="#14f195", highlightcolor="#14f195")
        self.weather_card.pack(fill="x")
        self.weather_title = tk.Label(self.weather_card, text="", bg="#0b1220", fg="#ff4fd8", font=("Arial", 15, "bold"))
        self.weather_title.pack(anchor="w")
        self.weather_icon = tk.Label(self.weather_card, text="", bg="#0b1220", fg="#6ef7ff", font=("Arial", 28, "bold"))
        self.weather_icon.pack(anchor="w", pady=(8, 4))
        self.weather_desc = tk.Label(self.weather_card, text="", bg="#0b1220", fg="#f8fafc", font=("Arial", 11))
        self.weather_desc.pack(anchor="w")
        self.weather_temp = tk.Label(self.weather_card, text="", bg="#0b1220", fg="#f8fafc", font=("Arial", 11))
        self.weather_temp.pack(anchor="w", pady=(6, 0))
        self.weather_details = tk.Label(self.weather_card, text="", bg="#0b1220", fg="#7d8ca7", justify="left")
        self.weather_details.pack(anchor="w", pady=(8, 0))

        chat_card = tk.Frame(left, bg="#0b1220", padx=18, pady=18, highlightthickness=1, highlightbackground="#14f195", highlightcolor="#14f195")
        chat_card.pack(fill="both", expand=True, pady=(14, 0))
        tk.Label(chat_card, text="💬 KI-Chat", bg="#0b1220", fg="#ff4fd8", font=("Arial", 12, "bold")).pack(anchor="w")
        tk.Label(chat_card, text="Frage nach Kleidung, Aktivitäten oder Tipps für das Wetter.", bg="#0b1220", fg="#7d8ca7", font=("Arial", 10)).pack(anchor="w", pady=(4, 8))

        chat_container = tk.Frame(chat_card, bg="#0b1220")
        chat_container.pack(fill="both", expand=True)
        self.chat_log = tk.Text(
            chat_container,
            height=14,
            bg="#040816",
            fg="#f8fafc",
            wrap="word",
            borderwidth=0,
            padx=8,
            pady=8,
            insertbackground="#6ef7ff",
        )
        self.chat_log.pack(side="left", fill="both", expand=True)
        self.chat_log.configure(state="disabled")
        self.chat_log.tag_configure("user", foreground="#ff4fd8", font=("Arial", 10, "bold"))
        self.chat_log.tag_configure("assistant", foreground="#6ef7ff", font=("Arial", 10))
        self.chat_log.tag_configure("system", foreground="#7d8ca7", font=("Arial", 10))
        scroll = ttk.Scrollbar(chat_container, orient="vertical", command=self.chat_log.yview)
        scroll.pack(side="right", fill="y")
        self.chat_log.configure(yscrollcommand=scroll.set)

        input_frame = tk.Frame(chat_card, bg="#0b1220")
        input_frame.pack(fill="x", pady=(10, 0))
        self.chat_entry = tk.Entry(
            input_frame,
            bg="#040816",
            fg="#f8fafc",
            insertbackground="#6ef7ff",
            relief="flat",
            bd=1,
            highlightthickness=1,
            highlightbackground="#14f195",
            highlightcolor="#14f195",
        )
        self.chat_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.chat_entry.bind("<Return>", lambda event: self.send_chat())
        self._create_button(input_frame, "Senden", self.send_chat).pack(side="right")

        right = tk.Frame(content, bg="#030711", padx=10)
        right.pack(side="right", fill="both")

        forecast_card = tk.Frame(right, bg="#0b1220", padx=18, pady=18, highlightthickness=1, highlightbackground="#14f195", highlightcolor="#14f195")
        forecast_card.pack(fill="both", expand=True)
        tk.Label(forecast_card, text="📅 7-Tage-Vorschau", bg="#0b1220", fg="#ff4fd8", font=("Arial", 12, "bold")).pack(anchor="w")
        self.forecast_tree = ttk.Treeview(
            forecast_card,
            columns=("tag", "zustand", "temperatur", "regen"),
            show="headings",
            height=10,
            style="Cyber.Treeview",
        )
        self.forecast_tree.heading("tag", text="Tag")
        self.forecast_tree.heading("zustand", text="Wetter")
        self.forecast_tree.heading("temperatur", text="Temp")
        self.forecast_tree.heading("regen", text="Regen")
        self.forecast_tree.column("tag", width=100, anchor="center")
        self.forecast_tree.column("zustand", width=180)
        self.forecast_tree.column("temperatur", width=110, anchor="center")
        self.forecast_tree.column("regen", width=80, anchor="center")
        self.forecast_tree.pack(fill="both", expand=True, pady=(8, 0))

    def _load_default_city(self):
        self.search_weather()

    def focus_city(self):
        self.city_entry.focus_set()
        self.city_entry.select_range(0, tk.END)

    def show_about(self):
        messagebox.showinfo(
            "Über Neon Weather AI",
            "Eine moderne Wetter-App mit KI-Chat und Wettervorhersage im Cyberpunk-Look.",
        )

    def search_weather(self):
        city = self.city_var.get().strip()
        if not city:
            messagebox.showwarning("Eingabe fehlt", "Bitte gib eine Stadt ein.")
            return

        self.status_var.set(f"Lade Wetterdaten für {city}...")
        self.root.update_idletasks()

        try:
            lat, lon, display_name = get_coordinates(city)
            result = get_weather(lat, lon)
            self.current_display_name = display_name
            self.current_weather = result["current"]
            self.current_today = get_daily_forecast_list(result["daily"])[0]
            self.current_days = get_daily_forecast_list(result["daily"])
            self._update_weather_view()
            self.status_var.set(f"Daten für {display_name} geladen")
        except LocationError as exc:
            self.status_var.set("Ort konnte nicht gefunden werden")
            messagebox.showerror("Ort nicht gefunden", str(exc))
        except WeatherError as exc:
            self.status_var.set("Wetterdaten konnten nicht geladen werden")
            messagebox.showerror("Wetterdienst Fehler", str(exc))

    def _update_weather_view(self):
        if not self.current_weather:
            return

        city_name = self.current_display_name or self.current_city
        code = self.current_weather["weather_code"]
        icon = weather_icon(code)
        text = weather_text(code)

        self.weather_title.configure(text=f"{city_name}")
        self.weather_icon.configure(text=f"{icon} {text}")
        self.weather_desc.configure(text=f"Aktuell: {text}")
        self.weather_temp.configure(text=f"{self.current_weather['temperature_2m']:.1f} °C (gefühlt {self.current_weather['apparent_temperature']:.1f} °C)")
        self.weather_details.configure(
            text=(
                f"Luftfeuchte: {self.current_weather['relative_humidity_2m']} %\n"
                f"Niederschlag: {self.current_weather['precipitation']} mm\n"
                f"Wind: {self.current_weather['wind_speed_10m']} km/h\n"
                f"Luftdruck: {self.current_weather['surface_pressure']} hPa"
            )
        )

        self._update_forecast_tree()
        self._append_chat_system_message(
            f"Wetterdaten für {city_name} geladen. Ich kann dir zu Kleidung, Aktivitäten oder Tipps helfen."
        )

    def _update_forecast_tree(self):
        for item in self.forecast_tree.get_children():
            self.forecast_tree.delete(item)

        for day in self.current_days:
            from icons import weekday_name

            weekday = weekday_name(day["date"])
            icon = weather_icon(day["weather_code"])
            text = weather_text(day["weather_code"])
            row_text = f"{icon} {text}"
            temp_text = f"{day['temp_min']:.0f}° / {day['temp_max']:.0f}°"
            rain_text = f"{day['precipitation_prob']:.0f}%"
            self.forecast_tree.insert("", "end", values=(weekday, row_text, temp_text, rain_text))

    def _append_chat_message(self, role, text):
        self.chat_log.configure(state="normal")
        self.chat_log.insert("end", f"{role}: {text}\n\n", role.lower())
        self.chat_log.configure(state="disabled")
        self.chat_log.yview("end")

    def _append_chat_system_message(self, text):
        self.chat_log.configure(state="normal")
        self.chat_log.insert("end", f"Assistent: {text}\n\n", "system")
        self.chat_log.configure(state="disabled")
        self.chat_log.yview("end")

    def send_chat(self):
        message = self.chat_entry.get().strip()
        if not message:
            return

        self._append_chat_message("Du", message)
        self.chat_entry.delete(0, tk.END)

        if not self.current_weather or not self.current_today or not self.current_display_name:
            self._append_chat_message("Assistent", "Bitte suche zuerst ein Wettergebiet, damit ich dir passende Tipps geben kann.")
            return

        if not GEMINI_API_KEY:
            self._append_chat_message("Assistent", "Für den KI-Chat fehlt der Gemini-API-Key in der .env-Datei.")
            return

        try:
            reply = generate_chat_reply(self.current_display_name, self.current_weather, self.current_today, message)
            self._append_chat_message("Assistent", reply)
        except GeminiError as exc:
            self._append_chat_message("Assistent", f"⚠️ {exc}")


def main():
    root = tk.Tk()
    app = WeatherAIApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
