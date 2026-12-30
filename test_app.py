"""Test de l'application dans Chromium. Lancer : python test_app.py"""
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

    # Pas de défilement horizontal sur téléphone
    page.set_viewport_size({"width": 375, "height": 800})
    assert page.evaluate("document.documentElement.scrollWidth") <= 375

    assert not errors, errors
    browser.close()

print("Tous les tests passent.")
