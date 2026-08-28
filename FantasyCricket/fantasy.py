import sys
import sqlite3
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QRadioButton, QListWidget, QLabel, QPushButton, QInputDialog, 
                             QMessageBox, QComboBox, QDialog, QButtonGroup)
from PyQt5.QtCore import Qt

class FantasyCricketApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fantasy Cricket Game")
        self.setGeometry(100, 100, 900, 600)
        
        # State Variables
        self.current_team_name = "None"
        self.points_available = 1000
        self.points_used = 0
        self.selected_players = []
        
        # Category Counters
        self.counts = {"BAT": 0, "BOW": 0, "AR": 0, "WK": 0}
        
        self.init_ui()
        self.toggle_ui_state(False) # Disabled initially until a New/Open team action occurs

    def init_ui(self):
        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Menu Bar Simulation
        menu_layout = QHBoxLayout()
        self.btn_new = QPushButton("NEW Team")
        self.btn_open = QPushButton("OPEN Team")
        self.btn_save = QPushButton("SAVE Team")
        self.btn_evaluate = QPushButton("EVALUATE Team")
        
        menu_layout.addWidget(self.btn_new)
        menu_layout.addWidget(self.btn_open)
        menu_layout.addWidget(self.btn_save)
        menu_layout.addWidget(self.btn_evaluate)
        main_layout.addLayout(menu_layout)
        
        # Connect Menu Buttons
        self.btn_new.clicked.connect(self.create_new_team)
        self.btn_open.clicked.connect(self.open_existing_team)
        self.btn_save.clicked.connect(self.save_current_team)
        self.btn_evaluate.clicked.connect(self.open_evaluation_screen)

        # Selections Header Layout
        self.lbl_bat = QLabel("Batsmen (BAT): 0")
        self.lbl_bow = QLabel("Bowlers (BOW): 0")
        self.lbl_ar = QLabel("Allrounders (AR): 0")
        self.lbl_wk = QLabel("Wicket-keeper (WK): 0")
        
        stats_layout = QHBoxLayout()
        stats_layout.addWidget(self.lbl_bat)
        stats_layout.addWidget(self.lbl_bow)
        stats_layout.addWidget(self.lbl_ar)
        stats_layout.addWidget(self.lbl_wk)
        main_layout.addLayout(stats_layout)

        # Points indicators
        self.lbl_points_avail = QLabel("Points Available: 1000")
        self.lbl_points_used = QLabel("Points Used: 0")
        self.lbl_team_title = QLabel("Team Name: None")
        
        points_layout = QHBoxLayout()
        points_layout.addWidget(self.lbl_points_avail)
        points_layout.addWidget(self.lbl_points_used)
        points_layout.addWidget(self.lbl_team_title)
        main_layout.addLayout(points_layout)

        # Core Working Area (Dual Box System)
        body_layout = QHBoxLayout()
        
        # Left Box System (Filters & Sourced Items)
        left_box = QVBoxLayout()
        self.radio_group = QButtonGroup()
        radio_layout = QHBoxLayout()
        
        self.rad_bat = QRadioButton("BAT")
        self.rad_bow = QRadioButton("BOW")
        self.rad_ar = QRadioButton("AR")
        self.rad_wk = QRadioButton("WK")
        
        self.radio_group.addButton(self.rad_bat)
        self.radio_group.addButton(self.rad_bow)
        self.radio_group.addButton(self.rad_ar)
        self.radio_group.addButton(self.rad_wk)
        
        radio_layout.addWidget(self.rad_bat)
        radio_layout.addWidget(self.rad_bow)
        radio_layout.addWidget(self.rad_ar)
        radio_layout.addWidget(self.rad_wk)
        left_box.addLayout(radio_layout)
        
        self.list_available = QListWidget()
        left_box.addWidget(self.list_available)
        body_layout.addLayout(left_box)
        
        # Right Box System (Chosen Squad)
        right_box = QVBoxLayout()
        right_box.addWidget(QLabel("Selected Squad Structure"))
        self.list_selected = QListWidget()
        right_box.addWidget(self.list_selected)
        body_layout.addLayout(right_box)
        
        main_layout.addLayout(body_layout)

        # Event listeners for item movements
        self.radio_group.buttonClicked.connect(self.load_category_players)
        self.list_available.itemDoubleClicked.connect(self.add_player_to_squad)
        self.list_selected.itemDoubleClicked.connect(self.remove_player_from_squad)

    def toggle_ui_state(self, enabled=True):
        self.list_available.setEnabled(enabled)
        self.list_selected.setEnabled(enabled)
        self.rad_bat.setEnabled(enabled)
        self.rad_bow.setEnabled(enabled)
        self.rad_ar.setEnabled(enabled)
        self.rad_wk.setEnabled(enabled)

    def update_screen_labels(self):
        self.lbl_points_avail.setText(f"Points Available: {self.points_available}")
        self.lbl_points_used.setText(f"Points Used: {self.points_used}")
        self.lbl_team_title.setText(f"Team Name: {self.current_team_name}")
        self.lbl_bat.setText(f"Batsmen (BAT): {self.counts['BAT']}")
        self.lbl_bow.setText(f"Bowlers (BOW): {self.counts['BOW']}")
        self.lbl_ar.setText(f"Allrounders (AR): {self.counts['AR']}")
        self.lbl_wk.setText(f"Wicket-keeper (WK): {self.counts['WK']}")

    def create_new_team(self):
        name, ok = QInputDialog.getText(self, "New Team", "Enter unique team name:")
        if ok and name.strip():
            self.current_team_name = name.strip()
            self.points_available = 1000
            self.points_used = 0
            self.selected_players = []
            self.counts = {"BAT": 0, "BOW": 0, "AR": 0, "WK": 0}
            self.list_selected.clear()
            self.toggle_ui_state(True)
            self.rad_bat.setChecked(True)
            self.load_category_players(self.rad_bat)
            self.update_screen_labels()

    def load_category_players(self, button):
        category = button.text()
        if category == "BOW": category = "BWL" # Database normalize conversion
        
        self.list_available.clear()
        try:
            conn = sqlite3.connect('cricket_db.db')
            cursor = conn.cursor()
            cursor.execute("SELECT player FROM stats WHERE ctg=?", (category,))
            players = cursor.fetchall()
            conn.close()
            
            for player in players:
                p_name = player[0]
                if p_name not in self.selected_players:
                    self.list_available.addItem(p_name)
        except Exception as error:
            QMessageBox.critical(self, "Database Error", f"Unable to fetch data: {str(error)}")

    def add_player_to_squad(self, item):
        player_name = item.text()
        
        try:
            conn = sqlite3.connect('cricket_db.db')
            cursor = conn.cursor()
            cursor.execute("SELECT ctg, value FROM stats WHERE player=?", (player_name,))
            ctg, value = cursor.fetchone()
            conn.close()
            
            display_ctg = "BOW" if ctg == "BWL" else ctg

            # Validation Constraints Checks
            if len(self.selected_players) >= 11:
                return QMessageBox.warning(self, "Limit Reached", "A fantasy squad can contain maximum 11 players.")
            if self.points_available < value:
                return QMessageBox.warning(self, "Insufficient Budget", "Not enough Points Available to buy this player.")
            if display_ctg == "WK" and self.counts["WK"] >= 1:
                return QMessageBox.warning(self, "Selection Violation", "You cannot select more than one wicket-keeper.")

            # Perform the addition updates
            self.selected_players.append(player_name)
            self.counts[display_ctg] += 1
            self.points_used += value
            self.points_available -= value
            
            self.list_selected.addItem(player_name)
            self.list_available.takeItem(self.list_available.row(item))
            self.update_screen_labels()
            
        except Exception as error:
            QMessageBox.critical(self, "Error", str(error))

    def remove_player_from_squad(self, item):
        player_name = item.text()
        try:
            conn = sqlite3.connect('cricket_db.db')
            cursor = conn.cursor()
            cursor.execute("SELECT ctg, value FROM stats WHERE player=?", (player_name,))
            ctg, value = cursor.fetchone()
            conn.close()
            
            display_ctg = "BOW" if ctg == "BWL" else ctg
            
            self.selected_players.remove(player_name)
            self.counts[display_ctg] -= 1
            self.points_used -= value
            self.points_available += value
            
            self.list_selected.takeItem(self.list_selected.row(item))
            
            # Refresh view box if category view matches
            active_button = self.radio_group.checkedButton()
            if active_button and active_button.text() == display_ctg:
                self.list_available.addItem(player_name)
                
            self.update_screen_labels()
        except Exception as error:
            QMessageBox.critical(self, "Error", str(error))

    def save_current_team(self):
        if len(self.selected_players) < 11:
            return QMessageBox.warning(self, "Incomplete Squad", "Saves require a full 11-player lineup choice.")
        
        try:
            conn = sqlite3.connect('cricket_db.db')
            cursor = conn.cursor()
            players_string = ",".join(self.selected_players)
            
            cursor.execute("INSERT INTO teams (name, players, value) VALUES (?, ?, ?)", 
                           (self.current_team_name, players_string, self.points_used))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Saved", f"Team '{self.current_team_name}' saved successfully!")
        except Exception as error:
            QMessageBox.critical(self, "Error", f"Could not save team data: {str(error)}")

    def open_existing_team(self):
        try:
            conn = sqlite3.connect('cricket_db.db')
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT name FROM teams")
            teams = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            if not teams:
                return QMessageBox.information(self, "No Saved Teams", "No saved configurations found in data records.")
                
            team_choice, ok = QInputDialog.getItem(self, "Open Team", "Select a saved roster:", teams, 0, False)
            if ok and team_choice:
                conn = sqlite3.connect('cricket_db.db')
                cursor = conn.cursor()
                cursor.execute("SELECT players, value FROM teams WHERE name=?", (team_choice,))
                players_str, value = cursor.fetchone()
                conn.close()
                
                self.current_team_name = team_choice
                self.selected_players = players_str.split(",")
                self.points_used = value
                self.points_available = 1000 - value
                
                # Recalculate categories split structure
                self.counts = {"BAT": 0, "BOW": 0, "AR": 0, "WK": 0}
                self.list_selected.clear()
                
                conn = sqlite3.connect('cricket_db.db')
                cursor = conn.cursor()
                for player in self.selected_players:
                    self.list_selected.addItem(player)
                    cursor.execute("SELECT ctg FROM stats WHERE player=?", (player,))
                    c_row = cursor.fetchone()
                    if c_row:
                        c = "BOW" if c_row[0] == "BWL" else c_row[0]
                        self.counts[c] += 1
                conn.close()
                
                self.toggle_ui_state(True)
                if self.radio_group.checkedButton():
                    self.load_category_players(self.radio_group.checkedButton())
                self.update_screen_labels()
        except Exception as error:
            QMessageBox.critical(self, "Error", str(error))

    def open_evaluation_screen(self):
        dialog = EvaluationDialog(self)
        dialog.exec_()


class EvaluationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Evaluate Team Performance")
        self.setMinimumSize(450, 400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Dropdown selection items
        selectors_layout = QHBoxLayout()
        self.combo_teams = QComboBox()
        self.combo_matches = QComboBox()
        self.combo_matches.addItems(["Match1"]) # Populating with sample matches
        
        selectors_layout.addWidget(QLabel("Select Team:"))
        selectors_layout.addWidget(self.combo_teams)
        selectors_layout.addWidget(QLabel("Select Match:"))
        selectors_layout.addWidget(self.combo_matches)
        layout.addLayout(selectors_layout)
        
        # Roster Breakdown Output List
        self.list_results = QListWidget()
        layout.addWidget(QLabel("Player Summary Points Breakdown:"))
        layout.addWidget(self.list_results)
        
        # Score presentation area
        self.lbl_final_score = QLabel("Total Cumulative Score: 0 Points")
        self.lbl_final_score.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lbl_final_score)
        
        self.btn_calc = QPushButton("Calculate Score")
        self.btn_calc.clicked.connect(self.process_score_evaluation)
        layout.addWidget(self.btn_calc)
        
        self.fetch_saved_teams()

    def fetch_saved_teams(self):
        try:
            conn = sqlite3.connect('cricket_db.db')
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT name FROM teams")
            teams = [row[0] for row in cursor.fetchall()]
            conn.close()
            self.combo_teams.addItems(teams)
        except Exception as error:
            print(f"Error reading dataset keys: {error}")

    def process_score_evaluation(self):
        team_selected = self.combo_teams.currentText()
        if not team_selected:
            return QMessageBox.warning(self, "Input missing", "Please pick a target profile team to run evaluations on.")
            
        self.list_results.clear()
        total_team_score = 0
        
        try:
            conn = sqlite3.connect('cricket_db.db')
            cursor = conn.cursor()
            cursor.execute("SELECT players FROM teams WHERE name=?", (team_selected,))
            players_list = cursor.fetchone()[0].split(",")
            
            for player in players_list:
                cursor.execute("SELECT * FROM match WHERE player=?", (player,))
                match_perf = cursor.fetchone()
                
                if match_perf:
                    # Match mapping metrics variables variables indices logic
                    _, scored, faced, fours, sixes, bowled, maiden, given, wkts, catches, stumping, ro = match_perf
                    p_score = 0
                    
                    # --- BATTING LOGIC RULES ---
                    p_score += (scored // 2)
                    if scored >= 100: p_score += 10
                    elif scored >= 50: p_score += 5
                    
                    strike_rate = (scored / faced * 100) if faced > 0 else 0
                    if 80 <= strike_rate <= 100: p_score += 2
                    elif strike_rate > 100: p_score += 4
                    
                    p_score += fours * 1 + sixes * 2
                    
                    # --- BOWLING LOGIC RULES ---
                    p_score += wkts * 10
                    if wkts >= 5: p_score += 10
                    elif wkts >= 3: p_score += 5
                    
                    overs_bowled = bowled / 6
                    economy = (given / overs_bowled) if overs_bowled > 0 else 0
                    if bowled > 0:
                        if economy < 2: p_score += 10
                        elif 2 <= economy <= 3.5: p_score += 7
                        elif 3.5 < economy <= 4.5: p_score += 4
                        
                    # --- FIELDING LOGIC RULES ---
                    p_score += (catches + stumping + ro) * 10
                    
                    total_team_score += p_score
                    self.list_results.addItem(f"{player: <20} -> {p_score} pts")
                else:
                    self.list_results.addItem(f"{player: <20} -> DNP (0 pts)")
                    
            conn.close()
            self.lbl_final_score.setText(f"Total Cumulative Score: {total_team_score} Points")
            
        except Exception as error:
            QMessageBox.critical(self, "Calculation Fail", str(error))


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = FantasyCricketApp()
    ex.show()
    sys.exit(app.exec_())