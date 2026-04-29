import threading
import tkinter as tk
from tkinter import messagebox

import pyttsx3
import speech_recognition as sr


class VoiceApp:
    """Aplicacion de escritorio para convertir voz a texto y texto a voz."""

    def __init__(self, root: tk.Tk) -> None:
        # Configuracion base de la ventana principal.
        self.root = root
        self.root.title("Demo STT + TTS")
        self.root.geometry("520x340")
        self.root.resizable(False, False)

        # recognizer maneja captura y transcripcion de audio.
        self.recognizer = sr.Recognizer()

        # Controla si la captura continua esta activa.
        self.is_recording = False

        # Referencia al hilo de grabacion para evitar duplicados.
        self.recording_thread = None


        self.status_var = tk.StringVar(value="Listo")

        # Construye widgets (titulo, caja de texto, botones, estado).
        self._build_ui()

    def _build_ui(self) -> None:
        # Contenedor principal para mantener margenes y distribucion.
        main_frame = tk.Frame(self.root, padx=16, pady=16)
        main_frame.pack(fill="both", expand=True)

        title = tk.Label(
            main_frame,
            text="Reconocimiento y Sintesis de Voz",
            font=("Segoe UI", 14, "bold"),
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            main_frame,
            text="Usa 'Grabar voz' para iniciar/detener dictado continuo.",
            font=("Segoe UI", 10),
            fg="#444",
        )
        subtitle.pack(anchor="w", pady=(4, 10))

        # Area donde se muestra el texto reconocido o escrito manualmente.
        self.text_box = tk.Text(main_frame, height=10, wrap="word", font=("Segoe UI", 11))
        self.text_box.pack(fill="both", expand=True)

        # Marco de botones para acciones principales.
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=(12, 8))

        self.record_btn = tk.Button(
            btn_frame,
            text="Grabar voz",
            width=16,
            command=self.toggle_recording,
            bg="#2D6A4F",
            fg="white",
            activebackground="#1B4332",
            relief="flat",
            padx=8,
            pady=8,
        )
        self.record_btn.pack(side="left")

        self.speak_btn = tk.Button(
            btn_frame,
            text="Reproducir texto",
            width=16,
            command=self.start_speaking,
            bg="#1D3557",
            fg="white",
            activebackground="#16324A",
            relief="flat",
            padx=8,
            pady=8,
        )
        self.speak_btn.pack(side="left", padx=(10, 0))

        # Etiqueta de estado para feedback al usuario.
        status = tk.Label(
            main_frame,
            textvariable=self.status_var,
            font=("Segoe UI", 10, "italic"),
            fg="#333",
        )
        status.pack(anchor="w", pady=(4, 0))

    def set_status(self, text: str) -> None:
        """Actualiza el mensaje de estado visible en la GUI."""
        self.status_var.set(text)

    def toggle_recording(self) -> None:
        """Inicia o detiene el dictado continuo segun el estado actual."""
        if not self.is_recording:
            self._start_continuous_recording()
        else:
            self._stop_continuous_recording()

    def _start_continuous_recording(self) -> None:
        # Activa modo grabacion continua y actualiza feedback visual.
        self.is_recording = True
        self.record_btn.config(text="Detener grabacion", bg="#9B2226", activebackground="#7F1D1D")
        self.set_status("Dictado activo: presiona de nuevo para detener")

        # Captura de audio en hilo separado para no congelar la interfaz.
        self.recording_thread = threading.Thread(target=self._record_voice_loop, daemon=True)
        self.recording_thread.start()

    def _stop_continuous_recording(self) -> None:
        # Señala al hilo que deje de escuchar en el siguiente ciclo.
        self.is_recording = False
        self.record_btn.config(text="Grabar voz", bg="#2D6A4F", activebackground="#1B4332")
        self.set_status("Dictado detenido")

    def _record_voice_loop(self) -> None:
        """Escucha en bucle y anexa cada fragmento hasta que el usuario detiene."""
        try:
            with sr.Microphone() as source:
                # Ajuste rapido al ruido ambiente antes de escuchar.
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                while self.is_recording:
                    try:
                        # Captura por bloques para poder parar con el boton cuando quieras.
                        audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=8)
                        text = self.recognizer.recognize_google(audio, language="es-ES")

                        # Las actualizaciones de widgets se hacen en el hilo principal.
                        self.root.after(0, self._on_record_success, text)
                    except sr.WaitTimeoutError:
                        # No dijo nada en ese segundo; continua esperando sin error.
                        continue
                    except sr.UnknownValueError:
                        # Si no se entiende un fragmento, se ignora y sigue el dictado.
                        continue
                    except sr.RequestError as err:
                        self.root.after(0, self._on_error, f"Error del servicio de reconocimiento: {err}")
                        self.is_recording = False
                    except Exception as err:
                        self.root.after(0, self._on_error, f"Error inesperado: {err}")
                        self.is_recording = False
        except sr.RequestError as err:
            self.root.after(0, self._on_error, f"Error del servicio de reconocimiento: {err}")
        except Exception as err:
            self.root.after(0, self._on_error, f"Error inesperado: {err}")
        finally:
            # Restablece estado visual cuando termine el hilo por parada manual o error.
            self.is_recording = False
            self.root.after(0, self._reset_record_button)

    def _reset_record_button(self) -> None:
        """Restaura boton y estado al modo inicial de grabacion."""
        self.record_btn.config(text="Grabar voz", bg="#2D6A4F", activebackground="#1B4332")
        if self.status_var.get() != "Error":
            self.set_status("Listo")

    def _on_record_success(self, text: str) -> None:
        """Anexa texto reconocido al contenido existente en la caja de texto."""
        current_text = self.text_box.get("1.0", tk.END).strip()
        if current_text:
            # Si ya hay contenido, agrega un espacio para continuar el parrafo.
            self.text_box.insert(tk.END, " " + text)
        else:
            self.text_box.insert(tk.END, text)
        self.set_status("Texto reconocido y anexado")

    def start_speaking(self) -> None:
        # Toma el texto completo actual para reproducirlo en voz alta.
        text = self.text_box.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Sin texto", "Escribe o graba un texto primero.")
            return

        # Deshabilita boton para evitar iniciar varias reproducciones simultaneas.
        self.speak_btn.config(state="disabled")
        self.set_status("Reproduciendo texto...")

        # TTS en hilo aparte para mantener la GUI responsiva.
        threading.Thread(target=self._speak_text, args=(text,), daemon=True).start()

    def _speak_text(self, text: str) -> None:
        """Reproduce el texto usando pyttsx3 y restablece estado al terminar."""
        try:
            # Crear un motor nuevo por reproduccion evita estados colgados del driver TTS.
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
            engine.stop()
            self.root.after(0, lambda: self.set_status("Listo"))
        except Exception as err:
            self.root.after(0, self._on_error, f"No se pudo reproducir audio: {err}")
        finally:
            # Boton activo otra vez al finalizar o fallar.
            self.root.after(0, lambda: self.speak_btn.config(state="normal"))

    def _on_error(self, msg: str) -> None:
        """Muestra un cuadro de error y actualiza estado."""
        self.set_status("Error")
        messagebox.showerror("Error", msg)


def main() -> None:
    # Punto de entrada: crea ventana, instancia app y arranca el loop de eventos.
    root = tk.Tk()
    app = VoiceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()