"""Страница «Результаты» — расчёт, таблица, AI-рекомендация"""
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from sizing_app.ui import styles
from sizing_app.ui.pages.base_page import BasePage
from sizing_app.data.repositories import DeviceRepository
from sizing_app.core import sizing


class ResultsPage(BasePage):
    def build(self):
        self.device_repo = DeviceRepository()

        self.title("Результаты подбора")

        # ---------------- Кнопки управления ----------------
        btn_frame = tk.Frame(self, bg=styles.BG)
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="🚀 Выполнить расчёт",
                  command=self.calculate,
                  font=styles.FONT_SUBTITLE,
                  bg=styles.SUCCESS, fg="white", bd=0,
                  padx=20, pady=5).pack(side="left", padx=8)

        tk.Button(btn_frame, text="🤖 AI-рекомендация",
                  command=self._ai_recommend,
                  font=styles.FONT_SUBTITLE,
                  bg="#8e44ad", fg="white", bd=0,
                  padx=20, pady=5).pack(side="left", padx=8)

        tk.Button(btn_frame, text="🗑 Очистить",
                  command=self._clear_table,
                  bg=styles.DANGER, fg="white", bd=0,
                  padx=15, pady=5).pack(side="left", padx=8)

        # ---------------- Таблица ----------------
        columns = ("Модель", "Тип", "Совместимость", "Расход (м³/ч)", "Примечание")
        self.tree = ttk.Treeview(self, columns=columns,
                                 show="headings", height=15)
        for col, w in zip(columns, (200, 130, 130, 130, 400)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="w")
        self.tree.pack(pady=10, padx=20, fill="both", expand=True)

        self.tree.tag_configure("ok", foreground="#1e8449")
        self.tree.tag_configure("limited", foreground="#b9770e")
        self.tree.tag_configure("bad", foreground="#a93226")

        self.tree.bind("<Double-1>", self._show_device_details)

        # ---------------- Итоговая строка ----------------
        self.summary = tk.Label(self, text="", bg=styles.BG, fg=styles.MUTED,
                                font=styles.FONT_BODY)
        self.summary.pack(pady=5)

    # ==================================================
    # РАСЧЁТ
    # ==================================================
    def calculate(self):
        # 1) Принцип выбран?
        principle = self.main.context.get("principle") or ""
        if not principle:
            messagebox.showwarning(
                "Не выбран принцип",
                "Выберите принцип измерения на странице «Принцип»."
            )
            return

        # 2) Параметры процесса
        fluid_page = self.main.get_page("Fluid")
        params = fluid_page.collect_process_params()

        if not params:
            messagebox.showerror(
                "Ошибка",
                "Проверьте параметры на странице «Жидкость»:\n"
                "все числовые поля должны содержать числа."
            )
            return

        # 2a) Физические проверки (из collect_process_params)
        if "_errors" in params:
            messagebox.showerror(
                "Ошибка ввода",
                "Исправьте:\n• " + "\n• ".join(params["_errors"])
            )
            return

        # 3) Запас по расходу
        extra_page = self.main.get_page("Extra")
        try:
            safety = extra_page.get_safety_margin()
        except Exception:
            safety = 0.0
        if not (0 <= safety <= 1):
            messagebox.showerror(
                "Ошибка",
                "Коэффициент запаса должен быть числом от 0 до 100%."
            )
            return

        flow_calc = params["flow"] * (1 + safety)

        # 4) Выбранные устройства
        selected_models = self.main.context.get("device_selection") or set()
        if not selected_models:
            messagebox.showwarning(
                "Не выбраны устройства",
                "Отметьте хотя бы одну модель на странице «Устройства»."
            )
            return

        # 5) Расчёт
        self._clear_table()
        results = []

        for model in sorted(selected_models):
            device = self.device_repo.get_by_model(model)
            if not device:
                continue

            try:
                status, msg = sizing.check_compatibility(
                    device=device,
                    flow=flow_calc,
                    temp=params["temp"],
                    pressure=params["pressure"],
                    density=params["density"],
                    viscosity=params["viscosity"],
                    sound_speed=params["sound_speed"],
                    conductivity=params["conductivity"],
                    pipe_outer_mm=params["pipe_outer_mm"],
                    pipe_wall_mm=params["pipe_wall_mm"],
                )
            except Exception as e:
                status = sizing.STATUS_LIMITED
                msg = f"Ошибка расчёта: {e}"

            status_label = sizing.STATUS_LABEL.get(status, status)
            tag = {
                sizing.STATUS_OK: "ok",
                sizing.STATUS_LIMITED: "limited",
                sizing.STATUS_INCOMPATIBLE: "bad",
            }.get(status, "")

            self.tree.insert("", tk.END,
                             values=(model, device.type, status_label,
                                     f"{flow_calc:.2f}", msg),
                             tags=(tag,))

            results.append({
                "device_model": model,
                "device_type": device.type,
                "device_id": device.id,
                "status": status_label,
                "message": msg,
                "flow": flow_calc,
                "temp": params["temp"],
                "pressure": params["pressure"],
            })

        # 6) Сохраняем в контекст
        self.main.context["sizing_results"] = results

        # 7) Итог
        n_ok = sum(1 for r in results if r["status"] == "Совместим")
        n_lim = sum(1 for r in results if r["status"] == "Ограниченно")
        n_bad = sum(1 for r in results if r["status"] == "Несовместим")
        self.summary.config(
            text=f"Всего: {len(results)} | "
                 f"Совместимо: {n_ok} | "
                 f"Ограниченно: {n_lim} | "
                 f"Несовместимо: {n_bad}"
        )

    # ==================================================
    # ОЧИСТКА
    # ==================================================
    def _clear_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.summary.config(text="")
        self.main.context["sizing_results"] = []

    # ==================================================
    # ДЕТАЛИ ПРИБОРА
    # ==================================================
    def _show_device_details(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        model = self.tree.item(sel[0])["values"][0]
        device = self.device_repo.get_by_model(model)
        if not device:
            return

        win = tk.Toplevel(self)
        win.title(f"Детали: {device.model}")
        win.geometry("560x480")
        win.configure(bg=styles.BG)

        text = tk.Text(win, wrap="word", font=styles.FONT_MONO,
                       bg=styles.INPUT_BG, fg=styles.FG, relief="flat")
        text.pack(fill="both", expand=True, padx=10, pady=10)

        info = [
            f"Модель: {device.model}",
            f"Тип: {device.type}",
            f"Описание: {device.description}",
            "",
            f"Диапазон расхода: {device.min_flow:g} – {device.max_flow:g} м³/ч",
            f"Температура: {device.min_temp:g} – {device.max_temp:g} °C",
            f"Макс. давление: {device.max_pressure:g} бар",
            f"Точность: {device.accuracy:g} %",
        ]
        if device.min_sound_speed is not None:
            info.append(
                f"Скорость звука: {device.min_sound_speed:g} – "
                f"{device.max_sound_speed:g} м/с"
            )
        if device.min_conductivity is not None:
            info.append(f"Мин. проводимость: {device.min_conductivity:g} мкС/см")
        if device.min_reynolds is not None:
            info.append(f"Мин. Re: {device.min_reynolds:g}")
        if device.manufacturer:
            info.append(f"Производитель: {device.manufacturer}")
        if device.datasheet_url:
            info.append(f"Даташит: {device.datasheet_url}")

        text.insert("1.0", "\n".join(info))
        text.config(state="disabled")

    # ==================================================
    # AI-РЕКОМЕНДАЦИЯ
    # ==================================================
    def _ai_recommend(self):
        from sizing_app.services.ai_service import ai_service, SYSTEM_HELP

        fluid_page = self.main.get_page("Fluid")
        params = fluid_page.collect_process_params()

        if not params or "_errors" in params:
            messagebox.showerror(
                "AI-подбор",
                "Сначала заполните параметры на странице «Жидкость»."
            )
            return

        fluid = self.main.context.get("fluid")
        fluid_name = fluid.name if fluid else "—"
        principle = self.main.context.get("principle") or "не выбран"

        results = self.main.context.get("sizing_results") or []
        if results:
            results_text = "\n".join(
                f"- {r['device_model']} ({r['device_type']}): "
                f"{r['status']} — {r['message']}"
                for r in results
            )
        else:
            results_text = "Расчёт ещё не выполнен."

        prompt = (
            f"Проанализируй условия подбора расходомера.\n\n"
            f"Вещество: {fluid_name}\n"
            f"Плотность: {params['density']} кг/м³\n"
            f"Вязкость: {params['viscosity']} мПа·с\n"
            f"Температура: {params['temp']} °C\n"
            f"Давление: {params['pressure']} бар\n"
            f"Расход: {params['flow']} м³/ч\n"
            f"Скорость звука: {params['sound_speed']} м/с\n"
            f"Проводимость: {params['conductivity']} мкС/см\n"
            f"Диаметр трубы (наруж.): {params['pipe_outer_mm']} мм, "
            f"стенка {params['pipe_wall_mm']} мм\n"
            f"Принцип: {principle}\n\n"
            f"Результаты автоматического расчёта:\n{results_text}\n\n"
            f"Дай:\n"
            f"1. Какие принципы измерения подойдут и почему.\n"
            f"2. Что стоит проверить дополнительно.\n"
            f"3. Какой из выбранных приборов выглядит оптимально."
        )

        win = tk.Toplevel(self)
        win.title("AI-рекомендация")
        win.geometry("720x520")
        win.configure(bg=styles.BG)

        text = tk.Text(win, wrap="word", font=styles.FONT_BODY,
                       bg=styles.INPUT_BG, fg=styles.FG)
        text.pack(fill="both", expand=True, padx=10, pady=10)
        text.insert("1.0", "Анализирую условия…")
        text.config(state="disabled")

        def on_done(success, answer):
            text.config(state="normal")
            text.delete("1.0", "end")
            if success:
                text.insert("1.0", answer)
            else:
                text.insert("1.0", "⚠ Ошибка:\n" + answer)
            text.config(state="disabled")

        def run():
            ok, ans = ai_service.ask(prompt, system=SYSTEM_HELP)
            self.after(0, lambda: on_done(ok, ans))

        threading.Thread(target=run, daemon=True).start()