"""Test de l'application dans Chromium. Lancer : python test_app.py"""
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

PAGE = (Path(__file__).resolve().parent / "index.html").as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 720, "height": 1500})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(PAGE, wait_until="domcontentloaded")

    def tab(name):
        if page.locator("#dlg[open]").count() == 0:
            page.click("#t-" + name)

    # La démonstration s'ouvre avec six relances
    assert page.inner_text("#ttl") == "6 dossiers à relancer"
    assert "Jardins du Vallon" in page.input_value("#txt")

    # Noter une relance, puis annuler
    tab("relances")
    page.click("#sent")
    assert page.inner_text("#ttl") == "5 dossiers à relancer"
    tab("dossiers")
    page.click("#undo")
    assert page.inner_text("#ttl") == "6 dossiers à relancer"

    # Import : une ligne correcte, une ligne à corriger
    tab("reglages")
    page.click("text=Coller des lignes")
    tab("reglages")
    page.fill("#paste", "Test SA\tHaie\tFacture\t1'250.50\t01.10.2026\nmauvais;x")
    tab("reglages")
    page.click("#imp")
    assert page.inner_text("#ttl") == "7 dossiers à relancer"
    assert page.input_value("#paste") == "mauvais;x"

    # Un devis accepté devient une facture
    tab("dossiers")
    page.click("[data-bill]")
    assert "Facture créée" in page.inner_text("#toast")

    # Ancienne sauvegarde (avant les sessions) reprise telle quelle
    page.evaluate("localStorage.removeItem('suivi-devis-sessions')")
    page.reload()
    assert page.inner_text("#cur option") == "Jardins du Vallon"
    assert page.locator("#rows tr").count() == 12

    # Tout effacer : confirmation, annulation, puis conservation après rechargement
    tab("dossiers")
    page.click("#wipe")
    assert page.locator("#rows tr").count() == 12
    page.click("#wipe")
    assert page.locator("#rows tr").count() == 0
    assert page.is_hidden("#fic")
    tab("dossiers")
    page.click("#undo")
    assert page.locator("#rows tr").count() == 12
    tab("dossiers")
    page.click("#wipe")
    page.click("#wipe")
    page.reload()
    assert page.locator("#rows tr").count() == 0
    assert page.inner_text("#ttl") == "Aucun dossier"

    # Deux sessions indépendantes
    assert page.is_hidden("#new")
    tab("reglages")
    page.click("#s-new")
    tab("reglages")
    page.fill("#n-n", "Menuiserie Été")
    tab("reglages")
    page.click("#new button")
    tab("dossiers")
    page.click("#a-new")
    page.fill("#a-c", "Client B")
    page.fill("#a-o", "Porte")
    page.fill("#a-m", "900")
    page.fill("#a-d", "2026-01-05")
    page.click("#add button.go")
    assert "Menuiserie Été" in page.input_value("#txt")
    tab("reglages")
    page.select_option("#cur", label="Mon entreprise")
    assert page.locator("#rows tr").count() == 0
    tab("reglages")
    page.select_option("#cur", label="Menuiserie Été")
    page.reload()
    assert page.locator("#rows tr").count() == 1

    # Fichier : enregistrer, supprimer la session, rouvrir
    with page.expect_download() as d:
        tab("reglages")
        page.click("#s-out")
    saved = d.value.path()
    assert d.value.suggested_filename.startswith("suivi-menuiserie-ete-")
    tab("reglages")
    page.click("#s-del")
    page.click("#s-del")
    assert page.locator("#cur option").count() == 1
    page.set_input_files("#s-file", saved)
    page.wait_for_selector("#rows tr", state="attached")
    tab("dossiers")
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
    tab("reglages")
    for _ in range(3):
        page.click("#s-del")
        page.click("#s-del")
    assert page.locator("#cur option").count() == 1
    assert page.inner_text("#co") == "Mon entreprise"

    # Pas de défilement horizontal sur téléphone
    page.set_viewport_size({"width": 375, "height": 800})
    assert page.evaluate("document.documentElement.scrollWidth") <= 375

    # Fiche : contact, numéro, modification, suppression
    page.set_viewport_size({"width": 1100, "height": 900})
    assert page.is_hidden("#demo")
    tab("relances")
    page.click("[data-add]")
    page.fill("#a-c", "Mme Test & Co")
    page.fill("#a-o", "Porte")
    page.fill("#a-m", "abc")
    page.click("#add button.go")
    assert page.locator("#dlg[open]").count() == 1  # montant refusé
    page.fill("#a-m", "1'250.50")
    page.select_option("#a-t", "facture")
    page.fill("#a-d", "2026-01-05")
    page.fill("#a-no", "F-7")
    page.fill("#a-em", "test@example.com")
    page.fill("#a-tel", "079 000 00 00")
    page.click("#add button.go")
    assert "facture n° F-7 du 05.01.2026" in page.input_value("#txt")
    assert page.get_attribute("#ml", "href").startswith("mailto:test@example.com?subject=Facture%20n%C2%B0%20F-7")
    assert page.get_attribute("#wa", "href").startswith("https://wa.me/41790000000?text=Bonjour")
    tab("relances")
    page.fill("#txt", "Texte & modifié ?")
    assert page.get_attribute("#ml", "href").endswith("body=Texte%20%26%20modifi%C3%A9%20%3F")
    assert "due" in page.get_attribute("#bak", "class")
    tab("dossiers")
    page.click("#rows [data-ed]")
    page.fill("#a-m", "900")
    page.click("#add button.go")
    assert "CHF 900" in page.input_value("#txt")
    tab("dossiers")
    page.click("#rows [data-ed]")
    page.click("#a-del")
    assert page.locator("#rows tr").count() == 0
    tab("dossiers")
    page.click("#undo")
    assert page.locator("#rows tr").count() == 1

    # IBAN : un chiffre faux est refusé, un bon apparaît dans le rappel
    tab("reglages")
    page.click("#cfg summary")
    tab("reglages")
    page.fill("#s-i", "CH93 0076 2011 6238 5295 8")
    page.locator("#s-i").blur()
    assert "IBAN" not in page.input_value("#txt")
    tab("reglages")
    page.fill("#s-i", "CH9300762011623852957")
    page.locator("#s-i").blur()
    assert "CH93 0076 2011 6238 5295 7" in page.input_value("#txt")

    # Sauvegarde et export : les nouveaux champs survivent, les formules sont neutralisées
    with page.expect_download() as d:
        tab("reglages")
        page.click("#s-out")
    assert "due" not in page.get_attribute("#bak", "class")
    page.set_input_files("#s-file", d.value.path())
    expect(page.locator("#cur option")).to_have_count(2)
    assert "F-7" in page.input_value("#txt") and "CH93" in page.input_value("#txt")
    tab("reglages")
    page.click("text=Coller des lignes")
    tab("reglages")
    page.fill("#paste", "=1+1;Haie;devis;500;01.10.2026;D-9;a@example.com;+41 79 000 00 00")
    tab("reglages")
    page.click("#imp")
    tab("reglages")
    page.click("text=Exporter pour Excel")
    with page.expect_download() as d:
        tab("reglages")
        page.click("#csv")
    csv = Path(d.value.path()).read_text(encoding="utf-8-sig")
    assert '"\'=1+1";"Haie"' in csv and '"D-9";"a@example.com";"+41 79 000 00 00"' in csv

    # La démonstration s'ouvre à part, sans toucher aux dossiers de l'utilisateur
    tab("reglages")
    page.click("#reset")
    assert page.is_visible("#demo") and page.locator("#rows tr").count() == 11
    assert page.locator("#cur option").count() == 3
    tab("relances")
    page.click("#go")
    assert page.inner_text("#ttl") == "Aucun dossier"

    # Onglets : un seul panneau visible, adresse et bouton Retour suivis
    page.set_viewport_size({"width": 360, "height": 800})
    for name in ["dossiers", "resume", "reglages", "relances"]:
        page.click("#t-" + name)
        assert page.locator("[role=tabpanel]:visible").count() == 1 and page.url.endswith("#" + name)
        assert page.evaluate("document.documentElement.scrollWidth") <= 360
    page.go_back()
    expect(page.locator("#p-reglages")).to_be_visible()

    assert not errors, errors
    browser.close()

print("Tous les tests passent.")
