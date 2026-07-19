import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import speech_recognition as sr
import threading
import time


class SpeechToTextApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Live Speech-to-Text Transcription")

        self.root.geometry("950x700")

        self.root.resizable(False, False)


        # Speech Recognition

        self.recognizer = sr.Recognizer()


        # Application States

        self.is_recording = False

        self.is_paused = False


        # Timer

        self.start_time = None

        self.elapsed_time = 0


        # Microphones

        self.microphones = []


        # Create UI

        self.create_interface()


        # Load microphones

        self.load_microphones()


    # =====================================================
    # CREATE USER INTERFACE
    # =====================================================

    def create_interface(self):


        # -----------------------------
        # HEADER
        # -----------------------------

        header = tk.Frame(
            self.root,
            height=80
        )

        header.pack(
            fill=tk.X
        )


        title = tk.Label(

            header,

            text="🎙️ Live Speech-to-Text",

            font=("Arial", 24, "bold")

        )

        title.pack(
            pady=20
        )


        # -----------------------------
        # MICROPHONE SECTION
        # -----------------------------

        microphone_frame = tk.LabelFrame(

            self.root,

            text="🎧 Audio Input",

            font=("Arial", 11, "bold"),

            padx=15,

            pady=15

        )

        microphone_frame.pack(

            fill=tk.X,

            padx=25,

            pady=10

        )


        microphone_label = tk.Label(

            microphone_frame,

            text="Microphone: ",

            font=("Arial", 11)

        )

        microphone_label.grid(

            row=0,

            column=0,

            padx=10

        )


        self.microphone_dropdown = ttk.Combobox(

            microphone_frame,

            width=60,

            state="readonly"

        )

        self.microphone_dropdown.grid(

            row=0,

            column=1,

            padx=10

        )


        refresh_button = tk.Button(

            microphone_frame,

            text="🔄 Refresh",

            command=self.load_microphones

        )

        refresh_button.grid(

            row=0,

            column=2,

            padx=10

        )


        # -----------------------------
        # STATUS AREA
        # -----------------------------

        status_frame = tk.Frame(

            self.root

        )

        status_frame.pack(

            pady=10

        )


        self.status_label = tk.Label(

            status_frame,

            text="● Ready",

            font=("Arial", 14, "bold")

        )

        self.status_label.grid(

            row=0,

            column=0,

            padx=40

        )


        self.timer_label = tk.Label(

            status_frame,

            text="00:00:00",

            font=("Arial", 14, "bold")

        )

        self.timer_label.grid(

            row=0,

            column=1,

            padx=40

        )


        # -----------------------------
        # AUDIO LEVEL METER
        # -----------------------------

        self.audio_level = ttk.Progressbar(

            self.root,

            orient="horizontal",

            length=700,

            mode="determinate",

            maximum=100

        )

        self.audio_level.pack(

            pady=10

        )


        # -----------------------------
        # CONTROL BUTTONS
        # -----------------------------

        button_frame = tk.Frame(

            self.root

        )

        button_frame.pack(

            pady=10

        )


        self.start_button = tk.Button(

            button_frame,

            text="🎙️ Start",

            width=15,

            font=("Arial", 11, "bold"),

            command=self.start_recording

        )

        self.start_button.grid(

            row=0,

            column=0,

            padx=5

        )


        self.pause_button = tk.Button(

            button_frame,

            text="⏸ Pause",

            width=15,

            font=("Arial", 11, "bold"),

            command=self.pause_recording,

            state=tk.DISABLED

        )

        self.pause_button.grid(

            row=0,

            column=1,

            padx=5

        )


        self.stop_button = tk.Button(

            button_frame,

            text="⏹ Stop",

            width=15,

            font=("Arial", 11, "bold"),

            command=self.stop_recording,

            state=tk.DISABLED

        )

        self.stop_button.grid(

            row=0,

            column=2,

            padx=5

        )


        # -----------------------------
        # TRANSCRIPT AREA
        # -----------------------------

        transcript_frame = tk.LabelFrame(

            self.root,

            text="📝 Live Transcript",

            font=("Arial", 11, "bold"),

            padx=10,

            pady=10

        )

        transcript_frame.pack(

            padx=25,

            pady=10,

            fill=tk.BOTH,

            expand=True

        )


        scrollbar = tk.Scrollbar(

            transcript_frame

        )

        scrollbar.pack(

            side=tk.RIGHT,

            fill=tk.Y

        )


        self.text_box = tk.Text(

            transcript_frame,

            height=18,

            width=110,

            font=("Arial", 12),

            wrap=tk.WORD,

            yscrollcommand=scrollbar.set

        )

        self.text_box.pack(

            fill=tk.BOTH,

            expand=True

        )


        scrollbar.config(

            command=self.text_box.yview

        )


        # -----------------------------
        # BOTTOM BUTTONS
        # -----------------------------

        bottom_frame = tk.Frame(

            self.root

        )

        bottom_frame.pack(

            pady=10

        )


        save_button = tk.Button(

            bottom_frame,

            text="💾 Save Transcript",

            width=20,

            command=self.save_transcript

        )

        save_button.grid(

            row=0,

            column=0,

            padx=10

        )


        clear_button = tk.Button(

            bottom_frame,

            text="🗑 Clear",

            width=20,

            command=self.clear_transcript

        )

        clear_button.grid(

            row=0,

            column=1,

            padx=10

        )


    # =====================================================
    # LOAD MICROPHONES
    # =====================================================

    def load_microphones(self):

        try:

            self.microphones = (

                sr.Microphone.list_microphone_names()

            )


            self.microphone_dropdown["values"] = (

                self.microphones

            )


            if self.microphones:

                self.microphone_dropdown.current(0)


            self.status_label.config(

                text=f"● {len(self.microphones)} microphones found"

            )

        except Exception as error:

            messagebox.showerror(

                "Microphone Error",

                str(error)

            )


    # =====================================================
    # START RECORDING
    # =====================================================

    def start_recording(self):

        if not self.microphones:

            messagebox.showerror(

                "Error",

                "No microphone detected."

            )

            return


        selected_index = (

            self.microphone_dropdown.current()

        )


        if selected_index == -1:

            messagebox.showwarning(

                "Warning",

                "Select a microphone first."

            )

            return


        self.is_recording = True

        self.is_paused = False


        self.start_time = time.time()


        self.start_button.config(

            state=tk.DISABLED

        )


        self.pause_button.config(

            state=tk.NORMAL,

            text="⏸ Pause"

        )


        self.stop_button.config(

            state=tk.NORMAL

        )


        self.microphone_dropdown.config(

            state=tk.DISABLED

        )


        self.status_label.config(

            text="🔴 Recording..."

        )


        self.update_timer()


        threading.Thread(

            target=self.record_audio,

            args=(selected_index,),

            daemon=True

        ).start()


    # =====================================================
    # RECORD AUDIO
    # =====================================================

    def record_audio(self, device_index):

        try:

            with sr.Microphone(

                device_index=device_index

            ) as source:


                self.recognizer.adjust_for_ambient_noise(

                    source,

                    duration=1

                )


                while self.is_recording:


                    if self.is_paused:

                        time.sleep(0.1)

                        continue


                    try:

                        audio = self.recognizer.listen(

                            source,

                            timeout=1,

                            phrase_time_limit=8

                        )


                        text = (

                            self.recognizer.recognize_google(

                                audio

                            )

                        )


                        self.root.after(

                            0,

                            self.add_transcript,

                            text

                        )


                    except sr.WaitTimeoutError:

                        continue


                    except sr.UnknownValueError:

                        continue


                    except sr.RequestError as error:

                        self.root.after(

                            0,

                            lambda: messagebox.showerror(

                                "Recognition Error",

                                str(error)

                            )

                        )

                        break


        except Exception as error:

            self.root.after(

                0,

                lambda: messagebox.showerror(

                    "Recording Error",

                    str(error)

                )

            )


    # =====================================================
    # ADD TEXT TO TRANSCRIPT
    # =====================================================

    def add_transcript(self, text):

        self.text_box.insert(

            tk.END,

            text + " "

        )


        self.text_box.see(

            tk.END

        )


    # =====================================================
    # PAUSE RECORDING
    # =====================================================

    def pause_recording(self):

        self.is_paused = not self.is_paused


        if self.is_paused:

            self.pause_button.config(

                text="▶ Resume"

            )


            self.status_label.config(

                text="⏸ Paused"

            )

        else:

            self.pause_button.config(

                text="⏸ Pause"

            )


            self.status_label.config(

                text="🔴 Recording..."

            )


    # =====================================================
    # STOP RECORDING
    # =====================================================

    def stop_recording(self):

        self.is_recording = False

        self.is_paused = False


        self.start_button.config(

            state=tk.NORMAL

        )


        self.pause_button.config(

            state=tk.DISABLED

        )


        self.stop_button.config(

            state=tk.DISABLED

        )


        self.microphone_dropdown.config(

            state="readonly"

        )


        self.status_label.config(

            text="● Recording Complete"

        )


        self.audio_level["value"] = 0


    # =====================================================
    # TIMER
    # =====================================================

    def update_timer(self):

        if self.is_recording:

            elapsed = int(

                time.time() - self.start_time

            )


            hours = elapsed // 3600

            minutes = (elapsed % 3600) // 60

            seconds = elapsed % 60


            timer_text = (

                f"{hours:02d}:"

                f"{minutes:02d}:"

                f"{seconds:02d}"

            )


            self.timer_label.config(

                text=timer_text

            )


            self.root.after(

                1000,

                self.update_timer

            )


    # =====================================================
    # SAVE TRANSCRIPT
    # =====================================================

    def save_transcript(self):

        transcript = self.text_box.get(

            "1.0",

            tk.END

        ).strip()


        if not transcript:

            messagebox.showwarning(

                "Warning",

                "No transcript available."

            )

            return


        file_path = filedialog.asksaveasfilename(

            defaultextension=".txt",

            filetypes=[

                ("Text Files", "*.txt"),

                ("All Files", "*.*")

            ]

        )


        if file_path:

            with open(

                file_path,

                "w",

                encoding="utf-8"

            ) as file:

                file.write(transcript)


            messagebox.showinfo(

                "Success",

                "Transcript saved successfully!"


            )


    # =====================================================
    # CLEAR TRANSCRIPT
    # =====================================================

    def clear_transcript(self):

        self.text_box.delete(

            "1.0",

            tk.END

        )


        self.status_label.config(

            text="● Transcript Cleared"

        )


# =========================================================
# RUN APPLICATION
# =========================================================

root = tk.Tk()

app = SpeechToTextApp(root)

root.mainloop()