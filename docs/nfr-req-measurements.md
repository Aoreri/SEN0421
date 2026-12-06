# NFR-REQ-01 ve NFR-REQ-02 ölçüm raporu

**Ölçüm günü:** 06.12.2026 · **Standart:** ISO/IEC/IEEE 12207 — Doğrulama ve Ölçme;
ISO/IEC 25010 — performans verimliliği (zaman davranışı) ve esneklik (kurulabilirlik).

Bu rapor, dönem sonu kabul kontrol listesinde açık kalan iki ölçümü kapatır. Sayılar
kaydedilen ortamın ölçümleridir; bütün donanımlar için süre garantisi değildir.

## NFR-REQ-01 — Sürüm bazlı gereksinim raporu (FR-REQ-02)

**Hedef:** 200 gereksinim ve 1.000 test vakasında sürüm izlenebilirlik raporu yerel
Compose ortamında p95 ≤ 2 saniye.

**Uç nokta:** `GET /api/releases/{id}/requirement-results`. Her gereksinim için bağlı
vaka sayısı ve vakanın **bu sürümün koşumlarındaki** en son (`executed_at`, `id`)
sonucu sayılır; sürümde sonucu olmayan vaka `Not Run` sayılır, katalog durumu
kullanılmaz. Arayüzde `/releases` ekranındaki "Sürüm Bazlı Gereksinim Sonuçları"
tablosunda gösterilir. Doğrulama testi:
`test_release_requirement_results_use_latest_release_execution`.

**Veri kümesi** ([betik](../quality/fr_req_02_benchmark.py)): gerçek HTTP API ile yeni
bir proje; 200 gereksinim, 1.000 test vakası, 1.500 vaka–gereksinim bağlantısı
(gereksinim başına 7–8 vaka), dört koşumda 1.000 yürütme, bunların 900'ünde sonuç
(Passed / Failed / Blocked / Skipped), 100'ü sürümde Not Run.

| Örnek | İlk | Medyan | P95 | Maksimum | Sınır | Karar |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 30 | 16,0 ms | 16,3 ms | **33,8 ms** | 33,9 ms | p95 ≤ 2.000 ms | Geçti |

Her yanıtta 200 satır ve satır başına `bağlı vaka = Passed + Failed + Blocked +
Skipped + Not Run` eşitliği doğrulandı. P95 en yakın üst sıra yöntemiyle (PLN-35 ile
aynı) hesaplandı; ilk örnek atılmadı. Ham örnekler:
[fr-req-02-performance.json](evidence/fr-req-02-performance.json).

## NFR-REQ-02 — Önbelleksiz Docker Compose kurulumu

**Hedef:** Belirtilen ön koşullarla, tek `docker compose up` akışıyla yığın 10 dakika
içinde sağlıklı hale gelir.

**Yöntem:** Yeni ve boş bir Compose projesi (`-p sds06nfr`, volume yok), imajlar
uygulama katmanında önbelleksiz yeniden derlendi ve temel imajlar yeniden denetlendi:

```sh
DEMO_MODE=1 docker compose -p sds06nfr build --no-cache --pull
DEMO_MODE=1 docker compose -p sds06nfr up -d --wait
```

| Başlangıç (UTC) | Bitiş (UTC) | Süre | Sonuç | Elle müdahale |
| --- | --- | ---: | --- | --- |
| 2026-12-06T18:03:16Z | 2026-12-06T18:04:20Z | **64 sn** | db, backend, frontend: Healthy | Yok |

**Ortam:** Windows 11 Pro, AMD Ryzen (12 mantıksal işlemci), Docker Engine 29.9.3,
Compose 5.7.1, `postgres:16` (16.16).

**Sınır:** `--no-cache` uygulama katmanlarını (pip / npm kurulumu, frontend build)
yeniden üretir; temel imaj katmanları makinede zaten bulunduğu için indirilmedi.
İlk kez indirilecek temel imajlar (postgres, python, node, nginx) bağlantı hızına
göre süreyi uzatır; 10 dakikalık sınıra karşı 9 dakikadan fazla pay vardır.
