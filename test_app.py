"""Test de l'application dans Chromium. Lancer : python test_app.py"""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGE = (Path(__file__).resolve().parent / "index.html").as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 720, "height": 1500})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(PAGE, wait_until="domcontentloaded")

    # La démonstration s'ouvre avec six relances
    assert page.inner_text("#ttl") == "6 dossiers à relancer"
    assert "Jardins du Vallon" in page.input_value("#txt")

    # Noter une relance, puis annuler
    page.click("#sent")
    assert page.inner_text("#ttl") == "5 dossiers à relancer"
    page.click("#undo")
    assert page.inner_text("#ttl") == "6 dossiers à relancer"

    # Import : une ligne correcte, une ligne à corriger
    page.click("text=Coller des lignes")
    page.fill("#paste", "Test SA\tHaie\tFacture\t1'250.50\t01.10.2026\nmauvais;x")
    page.click("#imp")
    assert page.inner_text("#ttl") == "7 dossiers à relancer"
    assert page.input_value("#paste") == "mauvais;x"

    # Un devis accepté devient une facture
    page.click("[data-bill]")
    assert "Facture créée" in page.inner_text("#toast")

    # Ancienne sauvegarde (avant les sessions) reprise telle quelle
    page.evaluate("localStorage.removeItem('suivi-devis-sessions')")
    page.reload()
    assert page.inner_text("#cur option") == "Jardins du Vallon"
    assert page.locator("#rows tr").count() == 12

    # Tout effacer : confirmation, annulation, puis conservation après rechargement
    page.click("#wipe")
    assert page.locator("#rows tr").count() == 12
    page.click("#wipe")
    assert page.locator("#rows tr").count() == 0
    assert page.is_hidden("#fic")
    page.click("#undo")
    assert page.locator("#rows tr").count() == 12
    page.click("#wipe")
    page.click("#wipe")
    page.reload()
    assert page.locator("#rows tr").count() == 0
    assert page.inner_text("#ttl") == "Aucun dossier"

    # Deux sessions indépendantes
    assert page.is_hidden("#new")
    page.click("#s-new")
    page.fill("#n-n", "Menuiserie Été")
    page.click("#new button")
    page.fill("#a-c", "Client B")
    page.fill("#a-o", "Porte")
    page.fill("#a-m", "900")
    page.fill("#a-d", "2026-01-05")
    page.click("#add button")
    assert "Menuiserie Été" in page.input_value("#txt")
    page.select_option("#cur", label="Mon entreprise")
    assert page.locator("#rows tr").count() == 0
    page.select_option("#cur", label="Menuiserie Été")
    page.reload()
    assert page.locator("#rows tr").count() == 1

    # Fichier : enregistrer, supprimer la session, rouvrir
    with page.expect_download() as d:
        page.click("#s-out")
    saved = d.value.path()
    assert d.value.suggested_filename.startswith("suivi-menuiserie-ete-")
    page.click("#s-del")
    page.click("#s-del")
    assert page.locator("#cur option").count() == 1
    page.set_input_files("#s-file", saved)
    page.wait_for_selector("#rows tr")
    assert page.locator("#cur option").count() == 2
    assert "Client B" in page.inner_text("#rows")

    # Fichiers étrangers ou piégés
    def send(text):
        page.set_input_files("#s-file", {"name": "x.json", "mimeType": "application/json", "buffer": text.encode()})
        page.wait_for_timeout(200)

    send("pas du json")
    assert "pas une session" in page.inner_text("#toast")
    assert page.locator("#cur option").count() == 2
    bad = {"c": "<img src=x onerror=boom()>", "o": "", "t": "devis", "m": 5, "d": "2026-01-01", "st": "zz", "id": "\"><img>"}
    send(json.dumps({"app": "suivi-devis", "session": {"set": {"n": "<b>X</b>"}, "list": [bad, {"c": "a", "d": "<img>"}]}}))
    assert "1 ligne(s) illisible(s)" in page.inner_text("#toast")
    assert page.locator("main img").count() == 0

    # Supprimer toutes les sessions laisse une session vide
    for _ in range(3):
        page.click("#s-del")
        page.click("#s-del")
    assert page.locator("#cur option").count() == 1
    assert page.inner_text("#co") == "Mon entreprise"

    # Pas de défilement horizontal sur téléphone
    page.set_viewport_size({"width": 375, "height": 800})
    assert page.evaluate("document.documentElement.scrollWidth") <= 375

    assert not errors, errors
    browser.close()

print("Tous les tests passent.")
