from rag_docs.sources.helsinki import file_name, parse_decision, parse_decision_links

LISTING = """
<div class="card"><h4 class="card__title">
  <a href="/fi/asia/hel-2026-016702/6fdd90bd-92b8-4eeb-b736-5c7193bc3806" class="card__link">§ 882</a></h4></div>
<div class="card"><h4 class="card__title">
  <a href="/fi/asia/6d595146-ed81-47f7-b51f-26d621949a57" class="card__link">§ 883</a></h4></div>
<a href="/fi/asia">Kaikki asiat</a>
"""

DECISION = """
<h1 class="issue__title">
  Valtuustoaloite, Hekalle vuokralaisten valinta
</h1>
<div class="issue__diarynumber"><label>Diaarinumero</label><span>HEL 2026-016702</span></div>
<ul class="issue__meetings-select">
  <li class="option" title="Helsingin kaupunginhallitus 43/30.11.2026"></li>
  <li class="option selected" title="Helsingin kaupunginhallitus 44/07.12.2026"></li>
</ul>
<div class="issue-content__container">
  <div class="SisaltoSektio"><h3>Päätös</h3><div><p>Kaupunginhallitus katsoi aloitteen loppuun käsitellyksi.</p></div></div>
  <h3><button>Päätösehdotus</button></h3>
  <div><p>Päätös on ehdotuksen mukainen.</p><button><span>Sulje</span></button></div>
  <h3>Esittelijän perustelut</h3>
  <div><p>Asukasvalinta siirtyy <a href="#">Hekalle</a> 1.6.2027.</p><p>&nbsp;</p></div>
  <div class="issue__attachments"><h3>Liitteet (pdf)</h3><a href="x.pdf">1. Aloite</a></div>
  <h3>Lisätiedot</h3>
  <div><p>Tommi Esimerkki, puhelin: 310 00000, tommi.esimerkki@hel.fi</p></div>
</div>
<footer><p>Helsingin kaupunki</p></footer>
"""


def test_listing_returns_decision_urls_in_order():
    assert parse_decision_links(LISTING) == [
        "https://paatokset.hel.fi/fi/asia/hel-2026-016702/6fdd90bd-92b8-4eeb-b736-5c7193bc3806",
        "https://paatokset.hel.fi/fi/asia/6d595146-ed81-47f7-b51f-26d621949a57",
    ]


def test_decision_sections_exclude_ui_text_attachments_contacts_and_footer():
    decision = parse_decision(DECISION, "https://paatokset.hel.fi/fi/asia/x")

    assert decision.title == "Valtuustoaloite, Hekalle vuokralaisten valinta"
    assert decision.diary_number == "HEL 2026-016702"
    assert decision.meeting == "Helsingin kaupunginhallitus 44/07.12.2026"
    assert decision.sections == [
        ("Päätös", "Kaupunginhallitus katsoi aloitteen loppuun käsitellyksi."),
        ("Päätösehdotus", "Päätös on ehdotuksen mukainen."),
        ("Esittelijän perustelut", "Asukasvalinta siirtyy Hekalle 1.6.2027."),
    ]
    markdown = decision.to_markdown()
    assert "Lähde: https://paatokset.hel.fi/fi/asia/x" in markdown
    assert "Sulje" not in markdown
    assert "Helsingin kaupunki" not in markdown


def test_file_name_is_stable_and_safe():
    assert (
        file_name("https://paatokset.hel.fi/fi/asia/hel-2026-016702/6fdd90bd-92b8-4eeb-b736-5c7193bc3806")
        == "hel-2026-016702-6fdd90bd.md"
    )
    assert file_name("https://paatokset.hel.fi/fi/asia/6d595146-ed81-47f7-b51f-26d621949a57") == "6d595146.md"
