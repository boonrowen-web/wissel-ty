from typing import List, Optional, Tuple
from Models import Project, Task, TaskStatus, TaskPriority
from Validators import valideer_taaktitel, valideer_prioriteit


def _kleur(tekst: str, kleur: str) -> str:
    """Voeg ANSI kleuren toe"""
    kleuren = {
        'groen': '\033[92m',
        'geel': '\033[93m',
        'rood': '\033[91m',
        'cyaan': '\033[96m',
        'grijs': '\033[90m',
        'paars': '\033[95m',
        'reset': '\033[0m',
        'bold': '\033[1m',
    }
    return f"{kleuren.get(kleur, '')}{tekst}{kleuren.get('reset', '')}"


class TaskManager:
    """Manager voor taakbeheer"""
    
    def __init__(self, storage=None):
        self.storage = storage
    
    def maak_taak_aan(self, project: Project, titel: str, beschrijving: Optional[str] = None,
                     prioriteit_str: str = "normaal") -> Tuple[bool, str, Optional[Task]]:
        """
        Maak een nieuwe taak aan in een project.
        
        Args:
            project: Het project waarin de taak wordt aangemaakt
            titel: De titel van de taak
            beschrijving: Optionele beschrijving van de taak
            prioriteit_str: De prioriteit als string
        
        Returns:
            Tuple van (succes, bericht, taak)
        """
        if project.is_gesloten():
            return False, "Kan geen taken toevoegen aan een gesloten project", None
        
        # Valideer titel
        is_geldig, foutbericht = valideer_taaktitel(titel, project.tasks)
        if not is_geldig:
            return False, foutbericht, None
        
        # Valideer prioriteit
        is_geldig, prioriteit = valideer_prioriteit(prioriteit_str)
        if not is_geldig:
            return False, prioriteit, None
        
        # Maak de taak aan
        nieuwe_taak = Task(titel, beschrijving, prioriteit)
        
        # Voeg toe aan project
        if project.voeg_taak_toe(nieuwe_taak):
            # Sla op schijf op
            if self.storage and self.storage.sla_project_op(project):
                return True, f"Taak '{titel}' succesvol aangemaakt", nieuwe_taak
            elif not self.storage:
                return True, f"Taak '{titel}' succesvol aangemaakt", nieuwe_taak
            else:
                # Verwijder uit project als opslaan mislukt
                project.tasks.remove(nieuwe_taak)
                return False, f"Taak kon niet opgeslagen worden", None
        
        return False, "Kon taak niet toevoegen", None
    
    def zoek_taak(self, project: Project, titel: str) -> Optional[Task]:
        """
        Zoek een taak in een project op titel.
        
        Args:
            project: Het project waarin gezocht wordt
            titel: De titel van de taak
        
        Returns:
            De gevonden taak of None
        """
        return next(
            (t for t in project.tasks if t.titel.lower() == titel.lower()),
            None
        )
    
    def wijzig_taakstatus(self, project: Project, taaktitel: str, 
                         nieuwe_status_str: str) -> Tuple[bool, str]:
        """
        Wijzig de status van een taak.
        
        Args:
            project: Het project van de taak
            taaktitel: De titel van de taak
            nieuwe_status_str: De nieuwe status als string
        
        Returns:
            Tuple van (succes, bericht)
        """
        taak = self.zoek_taak(project, taaktitel)
        
        if not taak:
            return False, f"Taak '{taaktitel}' niet gevonden"
        
        # Controleer of taak mag worden aangepast
        if not taak.kan_aangepast_worden():
            return False, "Afgeronde taken kunnen niet meer worden aangepast"
        
        # Parse de nieuwe status
        status_mapping = {
            'nieuw': TaskStatus.NIEUW,
            'bezig': TaskStatus.BEZIG,
            'afgerond': TaskStatus.AFGEROND
        }
        
        nieuwe_status_str_lower = nieuwe_status_str.lower()
        
        if nieuwe_status_str_lower not in status_mapping:
            return False, "Ongeldige status. Geldige statussen zijn: nieuw, bezig, afgerond"
        
        nieuwe_status = status_mapping[nieuwe_status_str_lower]
        
        # Wijzig de status
        if taak.wijzig_status(nieuwe_status):
            bericht = f"Status van taak '{taaktitel}' gewijzigd naar {nieuwe_status.value}"
            if taak.is_afgerond():
                bericht += f" (Afgerond op: {taak.afrondmoment.strftime('%Y-%m-%d %H:%M:%S')})"
            
            # Sla op schijf op
            if self.storage:
                self.storage.sla_project_op(project)
            
            return True, bericht
        else:
            return False, f"Status kan niet gewijzigd worden van {taak.status.value} naar {nieuwe_status_str}"
    
    def verwijder_taak(self, project: Project, taaktitel: str) -> Tuple[bool, str]:
        """
        Verwijder een taak uit een project.
        
        Args:
            project: Het project van de taak
            taaktitel: De titel van de taak
        
        Returns:
            Tuple van (succes, bericht)
        """
        taak = self.zoek_taak(project, taaktitel)
        
        if not taak:
            return False, f"Taak '{taaktitel}' niet gevonden"
        
        if not taak.is_afgerond():
            return False, "Alleen afgeronde taken kunnen verwijderd worden"
        
        project.tasks.remove(taak)
        
        # Sla op schijf op
        if self.storage:
            self.storage.sla_project_op(project)
        
        return True, f"Taak '{taaktitel}' succesvol verwijderd"
    
    def toon_takenlijst(self, project: Project) -> str:
        """
        Toon een overzicht van alle taken in een project.
        
        Args:
            project: Het project
        
        Returns:
            Een geformateerde string met de takenlijst
        """
        if not project.tasks:
            return "\n" + _kleur(f"📭 Geen taken in project '{project.naam}'", 'grijs')
        
        status_icons = {
            TaskStatus.NIEUW: "🆕",
            TaskStatus.BEZIG: "⏳",
            TaskStatus.AFGEROND: "✅"
        }
        
        prioriteit_colors = {
            TaskPriority.LAAG: 'groen',
            TaskPriority.NORMAAL: 'cyaan',
            TaskPriority.HOOG: 'rood'
        }
        
        overzicht = "\n" + _kleur("="*70, 'cyaan')
        overzicht += "\n" + _kleur(f"📋 TAKEN: {project.naam}", 'cyaan')
        overzicht += "\n" + _kleur("="*70, 'cyaan')
        overzicht += "\n" + f"{'#':<3} {'Status':<10} {'Taak':<35} {'Prioriteit':<12}"
        overzicht += "\n" + _kleur("-"*70, 'grijs')
        
        for i, taak in enumerate(project.tasks, 1):
            status_icon = status_icons.get(taak.status, "❓")
            taak_titel = taak.titel[:33]
            prioriteit_text = taak.prioriteit.value
            prioriteit_kleur = prioriteit_colors.get(taak.prioriteit, 'reset')
            
            prioriteit_colored = _kleur(prioriteit_text, prioriteit_kleur)
            overzicht += f"\n{i:<3} {status_icon:<10} {taak_titel:<35} {prioriteit_colored:<12}"
        
        overzicht += "\n" + _kleur("="*70, 'cyaan')
        
        return overzicht
    
    def toon_taakdetails(self, project: Project, taaktitel: str) -> str:
        """
        Toon gedetailleerde informatie over een taak.
        
        Args:
            project: Het project van de taak
            taaktitel: De titel van de taak
        
        Returns:
            Een geformateerde string met taakdetails
        """
        taak = self.zoek_taak(project, taaktitel)
        
        if not taak:
            return "\n" + _kleur(f"❌ Taak '{taaktitel}' niet gevonden", 'rood')
        
        status_icons = {
            TaskStatus.NIEUW: "🆕",
            TaskStatus.BEZIG: "⏳",
            TaskStatus.AFGEROND: "✅"
        }
        
        status_icon = status_icons.get(taak.status, "❓")
        
        details = "\n" + _kleur("="*70, 'paars')
        details += "\n" + _kleur("🔍 TAAKDETAILS", 'paars')
        details += "\n" + _kleur("="*70, 'paars')
        details += f"\n📌 Titel:        {taak.titel}"
        details += f"\n📝 Beschrijving: {taak.beschrijving or 'Geen beschrijving'}"
        details += f"\n⭐ Prioriteit:   {taak.prioriteit.value}"
        details += f"\n{status_icon} Status:       {taak.status.value.upper()}"
        details += f"\n📅 Aangemaakt:   {taak.aanmaakdatum.strftime('%Y-%m-%d %H:%M:%S')}"
        
        if taak.afrondmoment:
            details += f"\n⏱️  Afgerond:     {taak.afrondmoment.strftime('%Y-%m-%d %H:%M:%S')}"
        
        details += "\n" + _kleur("="*70, 'paars')
        
        return details
