#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.insert(0, r"c:\Users\tyron\OneDrive - Vonk\Documents\GitHub\Project-Task-management")

from Storage import StorageManager
from Project_manager import ProjectManager
from Task_manager import TaskManager

# Demo de visuele verbetering
print("\n" + "="*60)
print("  🎨 VISUELE VERBETERINGEN DEMO")
print("="*60)

storage = StorageManager()
pm = ProjectManager(storage)
tm = TaskManager(storage)

# Maak demo projecten aan
succes1, _, p1 = pm.maak_project_aan("WebApp", "Web applicatie")
succes2, _, p2 = pm.maak_project_aan("MobileApp", "Mobile app")
succes3, _, p3 = pm.maak_project_aan("Database", "Database redesign")

# Sluit een project
pm.sluit_project("Database")

# Voeg taken toe
tm.maak_taak_aan(p1, "Homepage", "Maak mooie homepage", "hoog")
tm.maak_taak_aan(p1, "Contact form", "Voeg contactformulier toe", "normaal")
tm.maak_taak_aan(p2, "Login screen", "Implementeer login", "hoog")
tm.maak_taak_aan(p2, "Settings", "Maak instellingen pagina", "laag")

# Update taken
tm.wijzig_taakstatus(p1, "Homepage", "bezig")
tm.wijzig_taakstatus(p2, "Settings", "afgerond")

# Toon projectoverzicht
print(pm.toon_projectoverzicht())

# Toon takenlijsten
print(tm.toon_takenlijst(p1))
print(tm.toon_takenlijst(p2))

# Toon taakdetails
print(tm.toon_taakdetails(p1, "Homepage"))

print("\n✨ Demo voltooid! Projecten opgeslagen in: projects/")
