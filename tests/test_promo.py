import pytest

from app.pricing import QuoteError, apply_promo, compute_quote


@pytest.mark.parametrize("code", [None, "", "   "])
def test_code_absent_ou_vide_ne_modifie_pas_le_devis(code):
    quote = compute_quote("team", 12, billing="yearly")

    assert apply_promo(quote, code) == quote


@pytest.mark.parametrize("code", ["LANCEMENT10", "  lancement10  "])
def test_code_lancement_est_insensible_a_la_casse_et_aux_espaces(code):
    quote = compute_quote("team", 12, billing="yearly")

    promoted_quote = apply_promo(quote, code)

    assert promoted_quote.yearly_total == 810.0
    assert promoted_quote.monthly_total == quote.monthly_total


def test_remise_cumulee_est_plafonnee_a_trente_pourcent():
    quote = compute_quote("enterprise", 25, billing="yearly")

    promoted_quote = apply_promo(quote, "PARTENAIRE20")

    assert promoted_quote.yearly_total == 1260.0


@pytest.mark.parametrize(
    "plan, seats, billing, code",
    [
        ("team", 12, "yearly", "NOEL50"),
        ("team", 12, "monthly", "LANCEMENT10"),
        ("starter", 10, "yearly", "PARTENAIRE20"),
        ("team", 3, "yearly", "LANCEMENT10"),
    ],
)
def test_code_promotionnel_invalide_leve_une_erreur(plan, seats, billing, code):
    quote = compute_quote(plan, seats, billing=billing)

    with pytest.raises(QuoteError):
        apply_promo(quote, code)
