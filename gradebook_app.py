import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class SimpleGradeBookCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Grade Book Calculator")
        self.root.geometry("600x500")
        
        self.students = {}
        
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        student_frame = ttk.LabelFrame(main_frame, text="Student Information")
        student_frame.pack(fill=tk.X, pady=10)

        name_frame = ttk.Frame(student_frame)
        name_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Label(name_frame, text="Student Name:").pack(side=tk.LEFT, padx=5)
        self.student_name_var = tk.StringVar()
        self.student_combobox = ttk.Combobox(name_frame, textvariable=self.student_name_var)
        self.student_combobox.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.student_combobox.bind("<<ComboboxSelected>>", self.load_student_grades)
        ttk.Button(name_frame, text="Add Student", command=self.add_student).pack(side=tk.LEFT, padx=5)

        grades_frame = ttk.LabelFrame(main_frame, text="Enter Grades")
        grades_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        entry_frame = ttk.Frame(grades_frame)
        entry_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(entry_frame, text="Course:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.assignment_var = tk.StringVar()
        ttk.Entry(entry_frame, textvariable=self.assignment_var).grid(row=0, column=1, padx=5, pady=5, sticky=tk.W+tk.E)

        ttk.Label(entry_frame, text="Score:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.score_var = tk.StringVar()
        ttk.Entry(entry_frame, textvariable=self.score_var).grid(row=1, column=1, padx=5, pady=5, sticky=tk.W+tk.E)

        ttk.Label(entry_frame, text="Out of:").grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        self.max_score_var = tk.StringVar()
        ttk.Entry(entry_frame, textvariable=self.max_score_var).grid(row=1, column=3, padx=5, pady=5, sticky=tk.W+tk.E)

        button_frame = ttk.Frame(grades_frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(button_frame, text="Add Grade", command=self.add_grade).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear Form", command=self.clear_grade_form).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete Selected", command=self.delete_selected_grade).pack(side=tk.LEFT, padx=5)

        table_frame = ttk.Frame(grades_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("Course", "Score", "Out Of", "Percentage")
        self.grade_tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            self.grade_tree.heading(col, text=col)
            self.grade_tree.column(col, width=100)
        self.grade_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.grade_tree.bind("<<TreeviewSelect>>", self.on_grade_select)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.grade_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.grade_tree.configure(yscrollcommand=scrollbar.set)

        summary_frame = ttk.LabelFrame(main_frame, text="Summary")
        summary_frame.pack(fill=tk.X, pady=10)

        summary_inner = ttk.Frame(summary_frame)
        summary_inner.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(summary_inner, text="Overall Average:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.average_var = tk.StringVar(value="0.0%")
        ttk.Label(summary_inner, textvariable=self.average_var, font=("TkDefaultFont", 12, "bold")).grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)

        ttk.Label(summary_inner, text="Letter Grade:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.letter_grade_var = tk.StringVar(value="N/A")
        ttk.Label(summary_inner, textvariable=self.letter_grade_var, font=("TkDefaultFont", 12, "bold")).grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)

        ttk.Button(summary_inner, text="Calculate Average", command=self.calculate_average).grid(row=1, column=0, columnspan=4, padx=5, pady=5)

        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM, pady=5)

        self.create_menu()
        self.load_data()
        self.update_student_combobox()

    def create_menu(self):
        menu_bar = tk.Menu(self.root)
        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="New Gradebook", command=self.new_gradebook)
        file_menu.add_command(label="Save", command=self.save_data)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        menu_bar.add_cascade(label="File", menu=file_menu)

        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menu_bar.add_cascade(label="Help", menu=help_menu)
        self.root.config(menu=menu_bar)

    def add_student(self):
        name = self.student_name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a student name")
            return
        if name not in self.students:
            self.students[name] = []
            self.update_student_combobox()
            self.student_combobox.set(name)
            self.clear_grade_tree()
            self.status_var.set(f"Student '{name}' added")
        else:
            self.student_combobox.set(name)
            self.load_student_grades()

    def update_student_combobox(self):
        self.student_combobox['values'] = list(self.students.keys())

    def add_grade(self):
        student_name = self.student_name_var.get()
        assignment = self.assignment_var.get().strip()
        score_text = self.score_var.get().strip()
        max_score_text = self.max_score_var.get().strip()
        if not student_name:
            messagebox.showerror("Error", "Please select or add a student")
            return
        if not assignment or not score_text or not max_score_text:
            messagebox.showerror("Error", "All fields are required")
            return
        try:
            score = float(score_text)
            max_score = float(max_score_text)
            if score < 0 or max_score <= 0 or score > max_score:
                messagebox.showerror("Error", "Invalid score values")
                return
            percentage = (score / max_score) * 100
        except ValueError:
            messagebox.showerror("Error", "Score and max score must be numbers")
            return
        if student_name not in self.students:
            self.students[student_name] = []
        self.students[student_name].append({
            "assignment": assignment,
            "score": score,
            "max_score": max_score,
            "percentage": percentage
        })
        self.grade_tree.insert("", "end", values=(
            assignment,
            f"{score:.1f}",
            f"{max_score:.1f}",
            f"{percentage:.1f}%"
        ))
        self.clear_grade_form()
        self.save_data()
        self.status_var.set(f"Grade for '{assignment}' added")

    def on_grade_select(self, event):
        if not self.grade_tree.selection():
            return
        item_id = self.grade_tree.selection()[0]
        item = self.grade_tree.item(item_id)
        values = item['values']
        if values:
            self.assignment_var.set(values[0])
            self.score_var.set(values[1])
            self.max_score_var.set(values[2])

    def delete_selected_grade(self):
        selection = self.grade_tree.selection()
        if not selection:
            messagebox.showerror("Error", "No grade selected")
            return
        student_name = self.student_name_var.get()
        if not student_name or student_name not in self.students:
            return
        item_id = selection[0]
        item = self.grade_tree.item(item_id)
        assignment = item['values'][0]
        for i, grade in enumerate(self.students[student_name]):
            if grade["assignment"] == assignment:
                self.students[student_name].pop(i)
                break
        self.grade_tree.delete(item_id)
        self.clear_grade_form()
        self.save_data()
        self.status_var.set(f"Grade for '{assignment}' deleted")

    def load_student_grades(self, event=None):
        student_name = self.student_name_var.get()
        if not student_name or student_name not in self.students:
            return
        self.clear_grade_tree()
        for grade in self.students[student_name]:
            self.grade_tree.insert("", "end", values=(
                grade["assignment"],
                f"{grade['score']:.1f}",
                f"{grade['max_score']:.1f}",
                f"{grade['percentage']:.1f}%"
            ))
        self.status_var.set(f"Loaded grades for {student_name}")

    def clear_grade_tree(self):
        for item in self.grade_tree.get_children():
            self.grade_tree.delete(item)

    def clear_grade_form(self):
        self.assignment_var.set("")
        self.score_var.set("")
        self.max_score_var.set("")

    def calculate_average(self):
        student_name = self.student_name_var.get()
        if not student_name or student_name not in self.students:
            messagebox.showerror("Error", "No student selected")
            return
        grades = self.students[student_name]
        if not grades:
            self.average_var.set("N/A")
            self.letter_grade_var.set("N/A")
            return
        total_score = sum(grade["score"] for grade in grades)
        total_max = sum(grade["max_score"] for grade in grades)
        if total_max > 0:
            average = (total_score / total_max) * 100
            self.average_var.set(f"{average:.1f}%")
            self.letter_grade_var.set(self.get_letter_grade(average))
        else:
            self.average_var.set("N/A")
            self.letter_grade_var.set("N/A")

    def get_letter_grade(self, percentage):
        if percentage >= 90:
            return "A"
        elif percentage >= 80:
            return "B"
        elif percentage >= 70:
            return "C"
        elif percentage >= 60:
            return "D"
        else:
            return "F"

    def save_data(self):
        try:
            with open("gradebook.json", "w") as file:
                json.dump(self.students, file)
            self.status_var.set("Data saved successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save data: {str(e)}")

    def load_data(self):
        try:
            if os.path.exists("gradebook.json"):
                with open("gradebook.json", "r") as file:
                    self.students = json.load(file)
                self.status_var.set("Data loaded successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {str(e)}")

    def new_gradebook(self):
        if messagebox.askyesno("New Gradebook", "Are you sure you want to create a new gradebook? All current data will be lost."):
            self.students = {}
            self.update_student_combobox()
            self.clear_grade_tree()
            self.student_name_var.set("")
            self.average_var.set("0.0%")
            self.letter_grade_var.set("N/A")
            self.status_var.set("New gradebook created")

    def show_about(self):
        messagebox.showinfo("About", "Simple Grade Book Calculator\nVersion 1.0\n\nA simple application to manage student grades.")

def main():
    root = tk.Tk()
    app = SimpleGradeBookCalculator(root)
    root.mainloop()

if __name__ == "__main__":
    main()
