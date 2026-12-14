import prioritize


def test_priority_kev_est_urgent():
    assert prioritize.priority_level(1.0, 0.0, True) == "Urgent"


def test_priority_cvss_eleve():
    assert prioritize.priority_level(9.8, 0.1, False) == "Élevée"


def test_priority_epss_eleve():
    assert prioritize.priority_level(5.0, 0.6, False) == "Élevée"


def test_priority_moyenne():
    assert prioritize.priority_level(7.5, 0.02, False) == "Moyenne"
    assert prioritize.priority_level(5.0, 0.2, False) == "Moyenne"


def test_priority_faible():
    assert prioritize.priority_level(4.0, 0.01, False) == "Faible"


def test_priority_cvss_absent():
    assert prioritize.priority_level(None, 0.01, False) == "Faible"
