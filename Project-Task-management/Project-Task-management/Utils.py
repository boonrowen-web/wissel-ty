import os
import sys


def wis_scherm():
    """Wis het scherm"""
    os.system('cls' if os.name == 'nt' else 'clear')


def _kleur(tekst: str, kleur: str) -> str:
    """Voeg ANSI kleuren toe aan tekst"""
    kleuren = {
        'blauw': '\033[94m',
        'groen': '\033[92m',
        'rood': '\033[91m',
        'geel': '\033[93m',
        'paars': '\033[95m',
        'cyaan': '\033[96m',
        'wit': '\033[97m',
        'grijs': '\033[90m',
        'reset': '\033[0m',
        'bold': '\033[1m',
        'dim': '\033[2m',
        'italic': '\033[3m',
        'underline': '\033[4m',
    }
    start = kleuren.get(kleur, '')
    einde = kleuren.get('reset', '')
    return f"{start}{tekst}{einde}"


def toon_menu():
    """Toon het hoofdmenu met flair"""
    print("\n" + _kleur("="*70, 'cyaan'))
    print(_kleur("🚀 PROJECT & TASK MANAGEMENT SYSTEEM 🚀".center(70), 'cyaan'))
    print(_kleur("\"Organize. Execute. Succeed.\"".center(70), 'cyaan'))
    print(_kleur("="*70, 'cyaan'))
    
    print("\n" + _kleur("PROJECTBEHEER", 'paars'))
    print(_kleur("-" * 70, 'paars'))
    print("   1. ⭐ Nieuw project aanmaken")
    print("   2. 📋 Projectoverzicht weergeven")
    print("   3. 🔒 Project sluiten")
    print("   4. 🗑️  Project verwijderen")
    
    print("\n" + _kleur("TAAKBEHEER", 'groen'))
    print(_kleur("-" * 70, 'groen'))
    print("   5. ➕ Taak aanmaken")
    print("   6. 🔄 Taakstatus wijzigen")
    print("   7. 📝 Taken weergeven")
    print("   8. 🔍 Taakdetails weergeven")
    print("   9. ❌ Taak verwijderen")
    
    print("\n" + _kleur("-" * 70, 'grijs'))
    print("   0. 👋 Afsluiten")
    print(_kleur("="*70 + "\n", 'cyaan'))


def lees_invoer(prompt: str, verplicht: bool = False) -> str:
    """
    Lees invoer van de gebruiker.
    
    Args:
        prompt: De prompt die wordt getoond
        verplicht: Of de invoer verplicht is
    
    Returns:
        De ingevoerde tekst
    """
    while True:
        waarde = input(f"{_kleur('▶', 'cyaan')} {prompt}: ").strip()
        
        if verplicht and not waarde:
            toon_bericht(f"{prompt} is verplicht", "fout")
            continue
        
        return waarde


def lees_keuzecijfer(prompt: str, min_val: int, max_val: int) -> int:
    """
    Lees een keuzecijfer van de gebruiker.
    
    Args:
        prompt: De prompt die wordt getoond
        min_val: Minimale waarde
        max_val: Maximale waarde
    
    Returns:
        Het gekozen getal
    """
    while True:
        try:
            waarde = int(input(f"{_kleur('▶', 'cyaan')} {prompt} ({min_val}-{max_val}): "))
            
            if min_val <= waarde <= max_val:
                return waarde
            
            toon_bericht(f"Voer een getal in tussen {min_val} en {max_val}", "fout")
        except ValueError:
            toon_bericht("Voer een geldig getal in", "fout")


def lees_ja_nee(prompt: str) -> bool:
    """
    Lees een ja/nee antwoord van de gebruiker.
    
    Args:
        prompt: De prompt die wordt getoond
    
    Returns:
        True voor ja, False voor nee
    """
    while True:
        antwoord = input(f"{_kleur('▶', 'cyaan')} {prompt} (j/n): ").lower().strip()
        
        if antwoord in ['j', 'ja', 'y', 'yes']:
            return True
        elif antwoord in ['n', 'nee', 'no']:
            return False
        
        toon_bericht("Voer 'j' voor ja of 'n' voor nee in", "fout")


def toon_bericht(bericht: str, soort: str = "info"):
    """
    Toon een bericht aan de gebruiker met flair.
    
    Args:
        bericht: Het bericht dat getoond wordt
        soort: Het soort bericht (info, succes, fout, waarschuwing)
    """
    symbolen = {
        'info': '💡',
        'succes': '✅',
        'fout': '❌',
        'waarschuwing': '⚠️'
    }
    
    kleuren = {
        'info': 'blauw',
        'succes': 'groen',
        'fout': 'rood',
        'waarschuwing': 'geel'
    }
    
    symbool = symbolen.get(soort, '')
    kleur = kleuren.get(soort, 'wit')
    
    print(_kleur(f"{symbool} {bericht}", kleur))


def wacht_op_enter():
    """Wacht tot de gebruiker op Enter drukt"""
    input(f"\n{_kleur('⏎ Druk op Enter om door te gaan...', 'grijs')}")


def toon_scheidingslijn():
    """Toon een decoratieve scheidingslijn"""
    print(_kleur("─" * 60, 'grijs'))
