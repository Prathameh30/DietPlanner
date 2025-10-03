import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import json
import os
import sqlite3
import csv
import random


class DietFitnessPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Diet & Fitness Planner System")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')

        # Initialize database
        self.init_database()

        # Create main interface
        self.create_main_interface()

        # Load user data
        self.current_user = None
        self.user_data = {}
        self.current_bmr = 0

    def init_database(self):
        """Initialize SQLite database for storing user data"""
        self.conn = sqlite3.connect('fitness_data.db')
        self.cursor = self.conn.cursor()

        # Create tables
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT,
                age INTEGER,
                gender TEXT,
                height REAL,
                weight REAL,
                activity_level TEXT,
                goal TEXT
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS diet_logs (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                date TEXT,
                meal_type TEXT,
                food_name TEXT,
                calories INTEGER,
                protein REAL,
                carbs REAL,
                fat REAL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS workout_logs (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                date TEXT,
                exercise_name TEXT,
                duration INTEGER,
                calories_burned INTEGER,
                sets INTEGER,
                reps INTEGER,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')

        self.conn.commit()

    def create_main_interface(self):
        """Create the main interface with tabs"""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Create tabs
        self.create_profile_tab()
        self.create_diet_tab()
        self.create_workout_tab()
        self.create_calculator_tab()
        self.create_progress_tab()
        self.create_meal_planner_tab()

    def create_profile_tab(self):
        """Create user profile tab"""
        profile_frame = ttk.Frame(self.notebook)
        self.notebook.add(profile_frame, text="User Profile")

        # Profile form
        ttk.Label(profile_frame, text="User Profile", font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=2,
                                                                                       pady=20)

        # Form fields
        ttk.Label(profile_frame, text="Name:").grid(row=1, column=0, sticky='w', padx=10, pady=5)
        self.name_entry = ttk.Entry(profile_frame, width=30)
        self.name_entry.grid(row=1, column=1, padx=10, pady=5)

        ttk.Label(profile_frame, text="Age:").grid(row=2, column=0, sticky='w', padx=10, pady=5)
        self.age_entry = ttk.Entry(profile_frame, width=30)
        self.age_entry.grid(row=2, column=1, padx=10, pady=5)

        ttk.Label(profile_frame, text="Gender:").grid(row=3, column=0, sticky='w', padx=10, pady=5)
        self.gender_var = tk.StringVar()
        gender_combo = ttk.Combobox(profile_frame, textvariable=self.gender_var, values=['Male', 'Female'], width=27)
        gender_combo.grid(row=3, column=1, padx=10, pady=5)

        ttk.Label(profile_frame, text="Height (cm):").grid(row=4, column=0, sticky='w', padx=10, pady=5)
        self.height_entry = ttk.Entry(profile_frame, width=30)
        self.height_entry.grid(row=4, column=1, padx=10, pady=5)

        ttk.Label(profile_frame, text="Weight (kg):").grid(row=5, column=0, sticky='w', padx=10, pady=5)
        self.weight_entry = ttk.Entry(profile_frame, width=30)
        self.weight_entry.grid(row=5, column=1, padx=10, pady=5)

        ttk.Label(profile_frame, text="Activity Level:").grid(row=6, column=0, sticky='w', padx=10, pady=5)
        self.activity_var = tk.StringVar()
        activity_combo = ttk.Combobox(profile_frame, textvariable=self.activity_var,
                                      values=['Sedentary', 'Lightly Active', 'Moderately Active', 'Very Active'],
                                      width=27)
        activity_combo.grid(row=6, column=1, padx=10, pady=5)

        ttk.Label(profile_frame, text="Goal:").grid(row=7, column=0, sticky='w', padx=10, pady=5)
        self.goal_var = tk.StringVar()
        goal_combo = ttk.Combobox(profile_frame, textvariable=self.goal_var,
                                  values=['Weight Loss', 'Weight Gain', 'Maintenance', 'Muscle Building'], width=27)
        goal_combo.grid(row=7, column=1, padx=10, pady=5)

        # Buttons
        button_frame = ttk.Frame(profile_frame)
        button_frame.grid(row=8, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Save Profile", command=self.save_profile).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Load Profile", command=self.load_profile).pack(side='left', padx=5)
        ttk.Button(button_frame, text="New Profile", command=self.clear_profile).pack(side='left', padx=5)

    def create_diet_tab(self):
        """Create diet tracking tab"""
        diet_frame = ttk.Frame(self.notebook)
        self.notebook.add(diet_frame, text="Diet Tracker")

        # Diet logging section
        ttk.Label(diet_frame, text="Diet Tracker", font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=4,
                                                                                    pady=10)

        # Food entry form
        food_frame = ttk.LabelFrame(diet_frame, text="Add Food Item")
        food_frame.grid(row=1, column=0, columnspan=4, padx=10, pady=10, sticky='ew')

        ttk.Label(food_frame, text="Meal Type:").grid(row=0, column=0, padx=5, pady=5)
        self.meal_type_var = tk.StringVar()
        meal_combo = ttk.Combobox(food_frame, textvariable=self.meal_type_var,
                                  values=['Breakfast', 'Lunch', 'Dinner', 'Snack'], width=15)
        meal_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(food_frame, text="Food Name:").grid(row=0, column=2, padx=5, pady=5)
        self.food_name_entry = ttk.Entry(food_frame, width=20)
        self.food_name_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(food_frame, text="Calories:").grid(row=1, column=0, padx=5, pady=5)
        self.calories_entry = ttk.Entry(food_frame, width=15)
        self.calories_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(food_frame, text="Protein (g):").grid(row=1, column=2, padx=5, pady=5)
        self.protein_entry = ttk.Entry(food_frame, width=15)
        self.protein_entry.grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(food_frame, text="Carbs (g):").grid(row=2, column=0, padx=5, pady=5)
        self.carbs_entry = ttk.Entry(food_frame, width=15)
        self.carbs_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(food_frame, text="Fat (g):").grid(row=2, column=2, padx=5, pady=5)
        self.fat_entry = ttk.Entry(food_frame, width=15)
        self.fat_entry.grid(row=2, column=3, padx=5, pady=5)

        ttk.Button(food_frame, text="Add Food", command=self.add_food_item).grid(row=3, column=0, columnspan=4, pady=10)

        # Diet log display
        log_frame = ttk.LabelFrame(diet_frame, text="Today's Diet Log")
        log_frame.grid(row=2, column=0, columnspan=4, padx=10, pady=10, sticky='ew')

        # Create treeview for diet log
        self.diet_tree = ttk.Treeview(log_frame, columns=('Meal', 'Food', 'Calories', 'Protein', 'Carbs', 'Fat'),
                                      show='headings')
        self.diet_tree.heading('Meal', text='Meal Type')
        self.diet_tree.heading('Food', text='Food Name')
        self.diet_tree.heading('Calories', text='Calories')
        self.diet_tree.heading('Protein', text='Protein (g)')
        self.diet_tree.heading('Carbs', text='Carbs (g)')
        self.diet_tree.heading('Fat', text='Fat (g)')

        for col in ('Meal', 'Food', 'Calories', 'Protein', 'Carbs', 'Fat'):
            self.diet_tree.column(col, width=100)

        self.diet_tree.grid(row=0, column=0, sticky='ew')

        # Scrollbar
        diet_scrollbar = ttk.Scrollbar(log_frame, orient='vertical', command=self.diet_tree.yview)
        diet_scrollbar.grid(row=0, column=1, sticky='ns')
        self.diet_tree.configure(yscrollcommand=diet_scrollbar.set)

        # Daily summary
        summary_frame = ttk.LabelFrame(diet_frame, text="Daily Summary")
        summary_frame.grid(row=3, column=0, columnspan=4, padx=10, pady=10, sticky='ew')

        self.total_calories_label = ttk.Label(summary_frame, text="Total Calories: 0")
        self.total_calories_label.grid(row=0, column=0, padx=10, pady=5)

        self.total_protein_label = ttk.Label(summary_frame, text="Total Protein: 0g")
        self.total_protein_label.grid(row=0, column=1, padx=10, pady=5)

        self.total_carbs_label = ttk.Label(summary_frame, text="Total Carbs: 0g")
        self.total_carbs_label.grid(row=0, column=2, padx=10, pady=5)

        self.total_fat_label = ttk.Label(summary_frame, text="Total Fat: 0g")
        self.total_fat_label.grid(row=0, column=3, padx=10, pady=5)

        ttk.Button(summary_frame, text="Refresh Summary", command=self.update_diet_summary).grid(row=1, column=0,
                                                                                                 columnspan=4, pady=10)

    def create_workout_tab(self):
        """Create workout tracking tab"""
        workout_frame = ttk.Frame(self.notebook)
        self.notebook.add(workout_frame, text="Workout Tracker")

        ttk.Label(workout_frame, text="Workout Tracker", font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=4,
                                                                                          pady=10)

        # Workout entry form
        exercise_frame = ttk.LabelFrame(workout_frame, text="Add Exercise")
        exercise_frame.grid(row=1, column=0, columnspan=4, padx=10, pady=10, sticky='ew')

        ttk.Label(exercise_frame, text="Exercise Name:").grid(row=0, column=0, padx=5, pady=5)
        self.exercise_name_entry = ttk.Entry(exercise_frame, width=20)
        self.exercise_name_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(exercise_frame, text="Duration (min):").grid(row=0, column=2, padx=5, pady=5)
        self.duration_entry = ttk.Entry(exercise_frame, width=15)
        self.duration_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(exercise_frame, text="Calories Burned:").grid(row=1, column=0, padx=5, pady=5)
        self.calories_burned_entry = ttk.Entry(exercise_frame, width=15)
        self.calories_burned_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(exercise_frame, text="Sets:").grid(row=1, column=2, padx=5, pady=5)
        self.sets_entry = ttk.Entry(exercise_frame, width=15)
        self.sets_entry.grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(exercise_frame, text="Reps:").grid(row=2, column=0, padx=5, pady=5)
        self.reps_entry = ttk.Entry(exercise_frame, width=15)
        self.reps_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(exercise_frame, text="Add Exercise", command=self.add_exercise).grid(row=2, column=2, columnspan=2,
                                                                                        pady=10)

        # Workout log display
        workout_log_frame = ttk.LabelFrame(workout_frame, text="Today's Workout Log")
        workout_log_frame.grid(row=2, column=0, columnspan=4, padx=10, pady=10, sticky='ew')

        # Create treeview for workout log
        self.workout_tree = ttk.Treeview(workout_log_frame,
                                         columns=('Exercise', 'Duration', 'Calories', 'Sets', 'Reps'), show='headings')
        self.workout_tree.heading('Exercise', text='Exercise Name')
        self.workout_tree.heading('Duration', text='Duration (min)')
        self.workout_tree.heading('Calories', text='Calories Burned')
        self.workout_tree.heading('Sets', text='Sets')
        self.workout_tree.heading('Reps', text='Reps')

        for col in ('Exercise', 'Duration', 'Calories', 'Sets', 'Reps'):
            self.workout_tree.column(col, width=120)

        self.workout_tree.grid(row=0, column=0, sticky='ew')

        # Scrollbar
        workout_scrollbar = ttk.Scrollbar(workout_log_frame, orient='vertical', command=self.workout_tree.yview)
        workout_scrollbar.grid(row=0, column=1, sticky='ns')
        self.workout_tree.configure(yscrollcommand=workout_scrollbar.set)

        # Workout summary
        workout_summary_frame = ttk.LabelFrame(workout_frame, text="Workout Summary")
        workout_summary_frame.grid(row=3, column=0, columnspan=4, padx=10, pady=10, sticky='ew')

        self.total_duration_label = ttk.Label(workout_summary_frame, text="Total Duration: 0 min")
        self.total_duration_label.grid(row=0, column=0, padx=10, pady=5)

        self.total_calories_burned_label = ttk.Label(workout_summary_frame, text="Total Calories Burned: 0")
        self.total_calories_burned_label.grid(row=0, column=1, padx=10, pady=5)

        ttk.Button(workout_summary_frame, text="Refresh Summary", command=self.update_workout_summary).grid(row=1,
                                                                                                            column=0,
                                                                                                            columnspan=2,
                                                                                                            pady=10)

    def create_calculator_tab(self):
        """Create health calculators tab"""
        calc_frame = ttk.Frame(self.notebook)
        self.notebook.add(calc_frame, text="Health Calculators")

        ttk.Label(calc_frame, text="Health Calculators", font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=2,
                                                                                          pady=20)

        # BMI Calculator
        bmi_frame = ttk.LabelFrame(calc_frame, text="BMI Calculator")
        bmi_frame.grid(row=1, column=0, padx=20, pady=10, sticky='ew')

        ttk.Label(bmi_frame, text="Height (cm):").grid(row=0, column=0, padx=5, pady=5)
        self.bmi_height_entry = ttk.Entry(bmi_frame, width=15)
        self.bmi_height_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(bmi_frame, text="Weight (kg):").grid(row=1, column=0, padx=5, pady=5)
        self.bmi_weight_entry = ttk.Entry(bmi_frame, width=15)
        self.bmi_weight_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(bmi_frame, text="Calculate BMI", command=self.calculate_bmi).grid(row=2, column=0, columnspan=2,
                                                                                     pady=10)

        self.bmi_result_label = ttk.Label(bmi_frame, text="BMI: --", font=('Arial', 12, 'bold'))
        self.bmi_result_label.grid(row=3, column=0, columnspan=2, pady=5)

        # BMR Calculator
        bmr_frame = ttk.LabelFrame(calc_frame, text="BMR Calculator")
        bmr_frame.grid(row=1, column=1, padx=20, pady=10, sticky='ew')

        ttk.Label(bmr_frame, text="Age:").grid(row=0, column=0, padx=5, pady=5)
        self.bmr_age_entry = ttk.Entry(bmr_frame, width=15)
        self.bmr_age_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(bmr_frame, text="Gender:").grid(row=1, column=0, padx=5, pady=5)
        self.bmr_gender_var = tk.StringVar()
        bmr_gender_combo = ttk.Combobox(bmr_frame, textvariable=self.bmr_gender_var, values=['Male', 'Female'],
                                        width=12)
        bmr_gender_combo.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(bmr_frame, text="Height (cm):").grid(row=2, column=0, padx=5, pady=5)
        self.bmr_height_entry = ttk.Entry(bmr_frame, width=15)
        self.bmr_height_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(bmr_frame, text="Weight (kg):").grid(row=3, column=0, padx=5, pady=5)
        self.bmr_weight_entry = ttk.Entry(bmr_frame, width=15)
        self.bmr_weight_entry.grid(row=3, column=1, padx=5, pady=5)

        ttk.Button(bmr_frame, text="Calculate BMR", command=self.calculate_bmr).grid(row=4, column=0, columnspan=2,
                                                                                     pady=10)

        self.bmr_result_label = ttk.Label(bmr_frame, text="BMR: -- calories/day", font=('Arial', 12, 'bold'))
        self.bmr_result_label.grid(row=5, column=0, columnspan=2, pady=5)

        # Daily Calorie Needs
        calorie_frame = ttk.LabelFrame(calc_frame, text="Daily Calorie Needs")
        calorie_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=10, sticky='ew')

        ttk.Label(calorie_frame, text="Activity Level:").grid(row=0, column=0, padx=5, pady=5)
        self.calorie_activity_var = tk.StringVar()
        calorie_activity_combo = ttk.Combobox(calorie_frame, textvariable=self.calorie_activity_var,
                                              values=['Sedentary', 'Lightly Active', 'Moderately Active',
                                                      'Very Active'], width=20)
        calorie_activity_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Button(calorie_frame, text="Calculate Daily Calories", command=self.calculate_daily_calories).grid(row=1,
                                                                                                               column=0,
                                                                                                               columnspan=2,
                                                                                                               pady=10)

        self.daily_calories_label = ttk.Label(calorie_frame, text="Daily Calories: -- calories/day",
                                              font=('Arial', 12, 'bold'))
        self.daily_calories_label.grid(row=2, column=0, columnspan=2, pady=5)

    def create_progress_tab(self):
        """Create progress tracking tab"""
        progress_frame = ttk.Frame(self.notebook)
        self.notebook.add(progress_frame, text="Progress Tracking")

        ttk.Label(progress_frame, text="Progress Tracking", font=('Arial', 16, 'bold')).grid(row=0, column=0,
                                                                                             columnspan=2, pady=20)

        # Weight tracking
        weight_frame = ttk.LabelFrame(progress_frame, text="Weight Tracking")
        weight_frame.grid(row=1, column=0, padx=20, pady=10, sticky='ew')

        ttk.Label(weight_frame, text="Current Weight (kg):").grid(row=0, column=0, padx=5, pady=5)
        self.current_weight_entry = ttk.Entry(weight_frame, width=15)
        self.current_weight_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Button(weight_frame, text="Log Weight", command=self.log_weight).grid(row=1, column=0, columnspan=2,
                                                                                  pady=10)

        # Export data
        export_frame = ttk.LabelFrame(progress_frame, text="Data Management")
        export_frame.grid(row=1, column=1, padx=20, pady=10, sticky='ew')

        ttk.Button(export_frame, text="Export Diet Data", command=self.export_diet_data).grid(row=0, column=0, pady=5)
        ttk.Button(export_frame, text="Export Workout Data", command=self.export_workout_data).grid(row=1, column=0,
                                                                                                    pady=5)
        ttk.Button(export_frame, text="Backup All Data", command=self.backup_data).grid(row=2, column=0, pady=5)

    def create_meal_planner_tab(self):
        """Create meal planner tab"""
        meal_frame = ttk.Frame(self.notebook)
        self.notebook.add(meal_frame, text="Meal Planner")

        ttk.Label(meal_frame, text="Meal Planner", font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=2,
                                                                                    pady=20)

        # Meal suggestions based on calorie needs
        suggestion_frame = ttk.LabelFrame(meal_frame, text="Meal Suggestions")
        suggestion_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=10, sticky='ew')

        ttk.Label(suggestion_frame, text="Target Calories:").grid(row=0, column=0, padx=5, pady=5)
        self.target_calories_entry = ttk.Entry(suggestion_frame, width=15)
        self.target_calories_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Button(suggestion_frame, text="Get Meal Plan", command=self.generate_meal_plan).grid(row=1, column=0,
                                                                                                 columnspan=2, pady=10)

        self.meal_plan_text = tk.Text(suggestion_frame, width=60, height=15)
        self.meal_plan_text.grid(row=2, column=0, columnspan=2, padx=10, pady=10)

        meal_scrollbar = ttk.Scrollbar(suggestion_frame, orient='vertical', command=self.meal_plan_text.yview)
        meal_scrollbar.grid(row=2, column=2, sticky='ns')
        self.meal_plan_text.configure(yscrollcommand=meal_scrollbar.set)

    # Profile Management Methods
    def save_profile(self):
        """Save user profile to database"""
        try:
            name = self.name_entry.get()
            age = int(self.age_entry.get())
            gender = self.gender_var.get()
            height = float(self.height_entry.get())
            weight = float(self.weight_entry.get())
            activity_level = self.activity_var.get()
            goal = self.goal_var.get()

            if not all([name, age, gender, height, weight, activity_level, goal]):
                messagebox.showerror("Error", "Please fill all fields")
                return

            # Insert or update user profile
            self.cursor.execute('''
                INSERT OR REPLACE INTO users (name, age, gender, height, weight, activity_level, goal)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, age, gender, height, weight, activity_level, goal))

            self.conn.commit()
            self.current_user = self.cursor.lastrowid

            messagebox.showinfo("Success", "Profile saved successfully!")

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values for age, height, and weight")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save profile: {str(e)}")

    def load_profile(self):
        """Load existing user profile"""
        try:
            self.cursor.execute('SELECT * FROM users ORDER BY id DESC LIMIT 1')
            user = self.cursor.fetchone()

            if user:
                self.current_user = user[0]
                self.name_entry.delete(0, tk.END)
                self.name_entry.insert(0, user[1])
                self.age_entry.delete(0, tk.END)
                self.age_entry.insert(0, str(user[2]))
                self.gender_var.set(user[3])
                self.height_entry.delete(0, tk.END)
                self.height_entry.insert(0, str(user[4]))
                self.weight_entry.delete(0, tk.END)
                self.weight_entry.insert(0, str(user[5]))
                self.activity_var.set(user[6])
                self.goal_var.set(user[7])

                messagebox.showinfo("Success", "Profile loaded successfully!")
            else:
                messagebox.showinfo("Info", "No profile found. Please create a new profile.")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load profile: {str(e)}")

    def clear_profile(self):
        """Clear all profile fields"""
        self.name_entry.delete(0, tk.END)
        self.age_entry.delete(0, tk.END)
        self.gender_var.set('')
        self.height_entry.delete(0, tk.END)
        self.weight_entry.delete(0, tk.END)
        self.activity_var.set('')
        self.goal_var.set('')
        self.current_user = None

    # Diet Tracking Methods
    def add_food_item(self):
        """Add food item to diet log"""
        if not self.current_user:
            messagebox.showerror("Error", "Please create/load a profile first")
            return

        try:
            meal_type = self.meal_type_var.get()
            food_name = self.food_name_entry.get()
            calories = int(self.calories_entry.get())
            protein = float(self.protein_entry.get() or 0)
            carbs = float(self.carbs_entry.get() or 0)
            fat = float(self.fat_entry.get() or 0)

            if not all([meal_type, food_name, calories]):
                messagebox.showerror("Error", "Please fill required fields (Meal Type, Food Name, Calories)")
                return

            current_date = date.today().strftime('%Y-%m-%d')

            self.cursor.execute('''
                INSERT INTO diet_logs (user_id, date, meal_type, food_name, calories, protein, carbs, fat)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.current_user, current_date, meal_type, food_name, calories, protein, carbs, fat))

            self.conn.commit()

            # Add to treeview
            self.diet_tree.insert('', 'end', values=(meal_type, food_name, calories, protein, carbs, fat))

            # Clear entries
            self.meal_type_var.set('')
            self.food_name_entry.delete(0, tk.END)
            self.calories_entry.delete(0, tk.END)
            self.protein_entry.delete(0, tk.END)
            self.carbs_entry.delete(0, tk.END)
            self.fat_entry.delete(0, tk.END)

            self.update_diet_summary()
            messagebox.showinfo("Success", "Food item added successfully!")

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add food item: {str(e)}")

    def update_diet_summary(self):
        """Update daily diet summary"""
        if not self.current_user:
            return

        try:
            current_date = date.today().strftime('%Y-%m-%d')

            self.cursor.execute('''
                SELECT SUM(calories), SUM(protein), SUM(carbs), SUM(fat)
                FROM diet_logs 
                WHERE user_id = ? AND date = ?
            ''', (self.current_user, current_date))

            result = self.cursor.fetchone()

            total_calories = result[0] or 0
            total_protein = result[1] or 0
            total_carbs = result[2] or 0
            total_fat = result[3] or 0

            self.total_calories_label.config(text=f"Total Calories: {total_calories}")
            self.total_protein_label.config(text=f"Total Protein: {total_protein:.1f}g")
            self.total_carbs_label.config(text=f"Total Carbs: {total_carbs:.1f}g")
            self.total_fat_label.config(text=f"Total Fat: {total_fat:.1f}g")

            # Load today's diet log
            self.cursor.execute('''
                SELECT meal_type, food_name, calories, protein, carbs, fat
                FROM diet_logs 
                WHERE user_id = ? AND date = ?
                ORDER BY id
            ''', (self.current_user, current_date))

            # Clear existing items
            for item in self.diet_tree.get_children():
                self.diet_tree.delete(item)

            # Add items to treeview
            for row in self.cursor.fetchall():
                self.diet_tree.insert('', 'end', values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to update diet summary: {str(e)}")

    # Workout Tracking Methods
    def add_exercise(self):
        """Add exercise to workout log"""
        if not self.current_user:
            messagebox.showerror("Error", "Please create/load a profile first")
            return

        try:
            exercise_name = self.exercise_name_entry.get()
            duration = int(self.duration_entry.get())
            calories_burned = int(self.calories_burned_entry.get())
            sets = int(self.sets_entry.get() or 0)
            reps = int(self.reps_entry.get() or 0)

            if not all([exercise_name, duration, calories_burned]):
                messagebox.showerror("Error", "Please fill required fields (Exercise Name, Duration, Calories Burned)")
                return

            current_date = date.today().strftime('%Y-%m-%d')

            self.cursor.execute('''
                INSERT INTO workout_logs (user_id, date, exercise_name, duration, calories_burned, sets, reps)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (self.current_user, current_date, exercise_name, duration, calories_burned, sets, reps))

            self.conn.commit()

            # Add to treeview
            self.workout_tree.insert('', 'end', values=(exercise_name, duration, calories_burned, sets, reps))

            # Clear entries
            self.exercise_name_entry.delete(0, tk.END)
            self.duration_entry.delete(0, tk.END)
            self.calories_burned_entry.delete(0, tk.END)
            self.sets_entry.delete(0, tk.END)
            self.reps_entry.delete(0, tk.END)

            self.update_workout_summary()
            messagebox.showinfo("Success", "Exercise added successfully!")

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add exercise: {str(e)}")

    def update_workout_summary(self):
        """Update daily workout summary"""
        if not self.current_user:
            return

        try:
            current_date = date.today().strftime('%Y-%m-%d')

            self.cursor.execute('''
                SELECT SUM(duration), SUM(calories_burned)
                FROM workout_logs 
                WHERE user_id = ? AND date = ?
            ''', (self.current_user, current_date))

            result = self.cursor.fetchone()

            total_duration = result[0] or 0
            total_calories_burned = result[1] or 0

            self.total_duration_label.config(text=f"Total Duration: {total_duration} min")
            self.total_calories_burned_label.config(text=f"Total Calories Burned: {total_calories_burned}")

            # Load today's workout log
            self.cursor.execute('''
                SELECT exercise_name, duration, calories_burned, sets, reps
                FROM workout_logs 
                WHERE user_id = ? AND date = ?
                ORDER BY id
            ''', (self.current_user, current_date))

            # Clear existing items
            for item in self.workout_tree.get_children():
                self.workout_tree.delete(item)

            # Add items to treeview
            for row in self.cursor.fetchall():
                self.workout_tree.insert('', 'end', values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to update workout summary: {str(e)}")

    # Health Calculator Methods
    def calculate_bmi(self):
        """Calculate BMI"""
        try:
            height = float(self.bmi_height_entry.get()) / 100  # Convert cm to meters
            weight = float(self.bmi_weight_entry.get())

            bmi = weight / (height ** 2)

            # BMI categories
            if bmi < 18.5:
                category = "Underweight"
                color = "blue"
            elif 18.5 <= bmi < 25:
                category = "Normal weight"
                color = "green"
            elif 25 <= bmi < 30:
                category = "Overweight"
                color = "orange"
            else:
                category = "Obese"
                color = "red"

            self.bmi_result_label.config(text=f"BMI: {bmi:.1f} ({category})", foreground=color)

        except ValueError:
            messagebox.showerror("Error", "Please enter valid height and weight values")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to calculate BMI: {str(e)}")

    def calculate_bmr(self):
        """Calculate Basal Metabolic Rate using Mifflin-St Jeor Equation"""
        try:
            age = int(self.bmr_age_entry.get())
            gender = self.bmr_gender_var.get()
            height = float(self.bmr_height_entry.get())
            weight = float(self.bmr_weight_entry.get())

            if gender == "Male":
                bmr = 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
            elif gender == "Female":
                bmr = 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
            else:
                messagebox.showerror("Error", "Please select gender")
                return

            self.bmr_result_label.config(text=f"BMR: {bmr:.0f} calories/day")

            # Store BMR for daily calorie calculation
            self.current_bmr = bmr

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to calculate BMR: {str(e)}")

    def calculate_daily_calories(self):
        """Calculate daily calorie needs based on activity level"""
        try:
            if not hasattr(self, 'current_bmr') or self.current_bmr == 0:
                messagebox.showerror("Error", "Please calculate BMR first")
                return

            activity_level = self.calorie_activity_var.get()

            activity_multipliers = {
                'Sedentary': 1.2,
                'Lightly Active': 1.375,
                'Moderately Active': 1.55,
                'Very Active': 1.725
            }

            if activity_level not in activity_multipliers:
                messagebox.showerror("Error", "Please select activity level")
                return

            daily_calories = self.current_bmr * activity_multipliers[activity_level]

            self.daily_calories_label.config(text=f"Daily Calories: {daily_calories:.0f} calories/day")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to calculate daily calories: {str(e)}")

    # Progress Tracking Methods
    def log_weight(self):
        """Log current weight for progress tracking"""
        if not self.current_user:
            messagebox.showerror("Error", "Please create/load a profile first")
            return

        try:
            weight = float(self.current_weight_entry.get())
            current_date = date.today().strftime('%Y-%m-%d')

            # Update weight in user profile
            self.cursor.execute('''
                UPDATE users SET weight = ? WHERE id = ?
            ''', (weight, self.current_user))

            self.conn.commit()

            self.current_weight_entry.delete(0, tk.END)
            messagebox.showinfo("Success", f"Weight logged: {weight} kg")

        except ValueError:
            messagebox.showerror("Error", "Please enter a valid weight value")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to log weight: {str(e)}")

    # Data Export Methods
    def export_diet_data(self):
        """Export diet data to CSV"""
        if not self.current_user:
            messagebox.showerror("Error", "Please create/load a profile first")
            return

        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )

            if filename:
                self.cursor.execute('''
                    SELECT date, meal_type, food_name, calories, protein, carbs, fat
                    FROM diet_logs 
                    WHERE user_id = ?
                    ORDER BY date DESC
                ''', (self.current_user,))

                with open(filename, 'w', newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(
                        ['Date', 'Meal Type', 'Food Name', 'Calories', 'Protein (g)', 'Carbs (g)', 'Fat (g)'])
                    writer.writerows(self.cursor.fetchall())

                messagebox.showinfo("Success", f"Diet data exported to {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to export diet data: {str(e)}")

    def export_workout_data(self):
        """Export workout data to CSV"""
        if not self.current_user:
            messagebox.showerror("Error", "Please create/load a profile first")
            return

        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )

            if filename:
                self.cursor.execute('''
                    SELECT date, exercise_name, duration, calories_burned, sets, reps
                    FROM workout_logs 
                    WHERE user_id = ?
                    ORDER BY date DESC
                ''', (self.current_user,))

                with open(filename, 'w', newline='') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(['Date', 'Exercise Name', 'Duration (min)', 'Calories Burned', 'Sets', 'Reps'])
                    writer.writerows(self.cursor.fetchall())

                messagebox.showinfo("Success", f"Workout data exported to {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to export workout data: {str(e)}")

    def backup_data(self):
        """Backup all data to JSON file"""
        if not self.current_user:
            messagebox.showerror("Error", "Please create/load a profile first")
            return

        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )

            if filename:
                backup_data = {}

                # Get user profile
                self.cursor.execute('SELECT * FROM users WHERE id = ?', (self.current_user,))
                user_data = self.cursor.fetchone()
                backup_data['profile'] = {
                    'name': user_data[1],
                    'age': user_data[2],
                    'gender': user_data[3],
                    'height': user_data[4],
                    'weight': user_data[5],
                    'activity_level': user_data[6],
                    'goal': user_data[7]
                }

                # Get diet logs
                self.cursor.execute('SELECT * FROM diet_logs WHERE user_id = ?', (self.current_user,))
                diet_data = self.cursor.fetchall()
                backup_data['diet_logs'] = [
                    {
                        'date': row[2],
                        'meal_type': row[3],
                        'food_name': row[4],
                        'calories': row[5],
                        'protein': row[6],
                        'carbs': row[7],
                        'fat': row[8]
                    } for row in diet_data
                ]

                # Get workout logs
                self.cursor.execute('SELECT * FROM workout_logs WHERE user_id = ?', (self.current_user,))
                workout_data = self.cursor.fetchall()
                backup_data['workout_logs'] = [
                    {
                        'date': row[2],
                        'exercise_name': row[3],
                        'duration': row[4],
                        'calories_burned': row[5],
                        'sets': row[6],
                        'reps': row[7]
                    } for row in workout_data
                ]

                with open(filename, 'w') as jsonfile:
                    json.dump(backup_data, jsonfile, indent=2)

                messagebox.showinfo("Success", f"All data backed up to {filename}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to backup data: {str(e)}")

    # Meal Planner Methods
    def generate_meal_plan(self):
        """Generate basic meal plan suggestions based on calorie target"""
        try:
            target_calories = int(self.target_calories_entry.get())

            # Basic meal distribution (approximate percentages)
            breakfast_calories = int(target_calories * 0.25)
            lunch_calories = int(target_calories * 0.35)
            dinner_calories = int(target_calories * 0.30)
            snack_calories = int(target_calories * 0.10)

            # Sample meal suggestions (in a real app, you'd have a proper database)
            meal_suggestions = {
                'breakfast': [
                    f"Oatmeal with fruits and nuts (~{breakfast_calories} cal)",
                    f"Greek yogurt with berries (~{breakfast_calories} cal)",
                    f"Whole grain toast with avocado (~{breakfast_calories} cal)",
                    f"Protein smoothie with banana (~{breakfast_calories} cal)"
                ],
                'lunch': [
                    f"Grilled chicken salad (~{lunch_calories} cal)",
                    f"Quinoa bowl with vegetables (~{lunch_calories} cal)",
                    f"Tuna sandwich with whole grain bread (~{lunch_calories} cal)",
                    f"Lentil soup with side salad (~{lunch_calories} cal)"
                ],
                'dinner': [
                    f"Baked salmon with sweet potato (~{dinner_calories} cal)",
                    f"Grilled chicken with brown rice (~{dinner_calories} cal)",
                    f"Vegetable stir-fry with tofu (~{dinner_calories} cal)",
                    f"Lean beef with roasted vegetables (~{dinner_calories} cal)"
                ],
                'snack': [
                    f"Mixed nuts (~{snack_calories} cal)",
                    f"Apple with peanut butter (~{snack_calories} cal)",
                    f"Greek yogurt (~{snack_calories} cal)",
                    f"Whole grain crackers with hummus (~{snack_calories} cal)"
                ]
            }

            meal_plan = f"""
DAILY MEAL PLAN - {target_calories} CALORIES

BREAKFAST ({breakfast_calories} calories):
• {random.choice(meal_suggestions['breakfast'])}

LUNCH ({lunch_calories} calories):
• {random.choice(meal_suggestions['lunch'])}

DINNER ({dinner_calories} calories):
• {random.choice(meal_suggestions['dinner'])}

SNACK ({snack_calories} calories):
• {random.choice(meal_suggestions['snack'])}

TIPS:
- Drink plenty of water throughout the day
- Include vegetables in every meal
- Choose whole grains over refined ones
- Limit processed foods and added sugars
- Adjust portions based on your hunger and activity level

Note: This is a basic meal plan. Consult with a nutritionist for personalized advice.
            """

            self.meal_plan_text.delete(1.0, tk.END)
            self.meal_plan_text.insert(1.0, meal_plan)

        except ValueError:
            messagebox.showerror("Error", "Please enter a valid target calorie value")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate meal plan: {str(e)}")

    def __del__(self):
        """Close database connection"""
        try:
            if hasattr(self, 'conn'):
                self.conn.close()
        except:
            pass


# Main application runner
def main():
    root = tk.Tk()
    app = DietFitnessPlanner(root)
    root.mainloop()


if __name__ == "__main__":
    main()
