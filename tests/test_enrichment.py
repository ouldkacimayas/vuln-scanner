import enrichment


def test_clean_version_simple():
    assert enrichment.clean_version("2.3.4") == "2.3.4"


def test_clean_version_distro_suffix():
    assert enrichment.clean_version("4.7p1 Debian 8ubuntu1") == "4.7p1"
    assert enrichment.clean_version("5.0.51a-3ubuntu5") == "5.0.51a"


def test_clean_version_range_dropped():
    assert enrichment.clean_version("3.X - 4.X") == ""


def test_clean_version_empty():
    assert enrichment.clean_version("") == ""


def test_cpe_application():
    assert enrichment.nmap_cpe_to_nvd("cpe:/a:apache:http_server", "2.2.8") \
        == "cpe:2.3:a:apache:http_server:2.2.8"


def test_cpe_without_version():
    assert enrichment.nmap_cpe_to_nvd("cpe:/a:samba:samba", "") \
        == "cpe:2.3:a:samba:samba"


def test_cpe_os_ignored():
    assert enrichment.nmap_cpe_to_nvd("cpe:/o:microsoft:windows", "") is None
    assert enrichment.nmap_cpe_to_nvd("cpe:/o:linux:linux_kernel", "") is None


def test_cpe_invalid():
    assert enrichment.nmap_cpe_to_nvd("", "1.0") is None
    assert enrichment.nmap_cpe_to_nvd("pas-un-cpe", "1.0") is None


def test_extract_cvss_v31():
    cve = {"metrics": {"cvssMetricV31": [
        {"cvssData": {"baseScore": 9.8, "vectorString": "AV:N",
                      "baseSeverity": "CRITICAL"}}]}}
    score, version, vector, severity = enrichment.extract_cvss(cve)
    assert score == 9.8
    assert version == "3.1"
    assert severity == "Critical"


def test_extract_cvss_v2():
    cve = {"metrics": {"cvssMetricV2": [
        {"cvssData": {"baseScore": 7.5, "vectorString": "AV:N"},
         "baseSeverity": "HIGH"}]}}
    score, version, vector, severity = enrichment.extract_cvss(cve)
    assert score == 7.5
    assert version == "2.0"
    assert severity == "High"


def test_extract_cvss_absent():
    assert enrichment.extract_cvss({"metrics": {}}) == (None, "", "", "")


def test_get_description_en():
    cve = {"descriptions": [
        {"lang": "fr", "value": "Texte FR"},
        {"lang": "en", "value": "Texte EN"}]}
    assert enrichment.get_description(cve) == "Texte EN"
