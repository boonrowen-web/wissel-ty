from typing import List, Optional, Tuple
from Models import Project, ProjectStatus
from Validators import valideer_projectnaam, valideer_projectsluitng
from Storage import StorageManager


def _kleur(tekst: str, kleur: str) -> str:
    """Voeg ANSI kleuren toe"""
    kleuren = {
        'groen': '\033[92m',
        'geel': '\033[93m',
        'rood': '\033[91m',
        'cyaan': '\033[96m',
        'grijs': '\033[90m',
        'reset': '\033[0m',
        'bold': '\033[1m',
    }
    return f"{kleuren.get(kleur, '')}{tekst}{kleuren.get('reset', '')}"


class ProjectManager:
    """Manager voor projectbeheer"""
    
    def __init__(self, storage: Optional[StorageManager] = None):
        self.storage = storage or StorageManager()
        self.projecten: List[Project] = []
        self._laad_projecten_van_schijf()
    
    def _laad_projecten_van_schijf(self):
        """Laad alle projecten van schijf in het geheugen"""
        self.projecten = self.storage.laad_alle_projecten()
    
    def maak_project_aan(self, naam: str, beschrijving: Optional[str] = None) -> Tuple[bool, str, Optional[Project]]:
        """
        Maak een nieuw project aan.
        
        Args:
            naam: De naam van het project
            beschrijving: Optionele beschrijving van het project
        
        Returns:
            Tuple van (succes, bericht, project)
        """
        is_geldig, foutbericht = valideer_projectnaam(naam, self.projecten)
        
        if not is_geldig:
            return False, foutbericht, None
        
        nieuw_project = Project(naam, beschrijving)
        self.projecten.append(nieuw_project)
        
        # Sla op schijf op
        if self.storage.sla_project_op(nieuw_project):
            return True, f"Project '{naam}' succesvol aangemaakt", nieuw_project
        else:
            # Verwijder uit geheugen als opslaan mislukt
            self.projecten.remove(nieuw_project)
            return False, f"Project '{naam}' kon niet opgeslagen worden", None
    
    def zoek_project(self, naam: str) -> Optional[Project]:
        """
        Zoek een project op naam.
        
        Args:
            naam: De naam van het project
        
        Returns:
            Het gevonden project of None
        """
        return next(
            (p for p in self.projecten if p.naam.lower() == naam.lower()),
            None
        )
    
    def haal_alle_projecten_op(self) -> List[Project]:
        """Haal alle projecten op"""
        return self.projecten.copy()
    
    def sluit_project(self, projectnaam: str) -> Tuple[bool, str]:
        """
        Sluit een project.
        
        Args:
            projectnaam: De naam van het project
        
        Returns:
            Tuple van (succes, bericht)
        """
        project = self.zoek_project(projectnaam)
        
        if not project:
            return False, f"Project '{projectnaam}' niet gevonden"
        
        is_geldig, bericht = valideer_projectsluitng(project)
        
        if not is_geldig:
            return False, bericht
        
        if project.sluit_project():
            # Sla op schijf op
            if self.storage.sla_project_op(project):
                return True, f"Project '{projectnaam}' succesvol gesloten"
            else:
                return False, "Project kon niet opgeslagen worden"
        
        return False, "Kon project niet sluiten"
    
    def verwijder_project(self, projectnaam: str) -> Tuple[bool, str]:
        """
        Verwijder een project.
        
        Args:
            projectnaam: De naam van het project
        
        Returns:
            Tuple van (succes, bericht)
        """
        project = self.zoek_project(projectnaam)
        
        if not project:
            return False, f"Project '{projectnaam}' niet gevonden"
        
        if not project.is_gesloten():
            return False, "Alleen gesloten projecten kunnen verwijderd worden"
        
        self.projecten.remove(project)
        
        # Verwijder van schijf
        if self.storage.verwijder_project(projectnaam):
            return True, f"Project '{projectnaam}' succesvol verwijderd"
        else:
            return False, "Project kon niet verwijderd worden"
    
    def toon_projectoverzicht(self) -> str:
        """
        Toon een overzicht van alle projecten.
        
        Returns:
            Een geformateerde string met het projectoverzicht
        """
        if not self.projecten:
            return "\n" + _kleur("📭 Geen projecten gevonden", 'grijs')
        
        overzicht = "\n" + _kleur("="*70, 'cyaan')
        overzicht += "\n" + _kleur("📊 PROJECTOVERZICHT", 'cyaan')
        overzicht += "\n" + _kleur("="*70, 'cyaan')
        overzicht += "\n" + f"{'#':<3} {'Status':<8} {'Projectnaam':<35} {'Status':<15} {'Taken':<5}"
        overzicht += "\n" + _kleur("-"*70, 'grijs')
        
        for i, project in enumerate(self.projecten, 1):
            status_icon = "🔒" if project.is_gesloten() else "🟢"
            status_text = project.status.value
            naam = project.naam[:33]
            aantal_taken = project.aantal_taken()
            
            overzicht += f"\n{i:<3} {status_icon:<8} {naam:<35} {status_text:<15} {aantal_taken:<5}"
        
        overzicht += "\n" + _kleur("="*70, 'cyaan')
        
        return overzicht
