# BIST AI Trader V4

V3'un teknik taramasi ve 100.000 TL sanal portfoyu korunur. V4 ile THYAO, ASELS, GARAN icin:
- Strateji getirisi ile **ayni %10 pozisyon limiti ve %90 nakit** varsayimina sahip al-tut karsilastirmasi
- Kapanmis islemlerde kazanan/kaybeden sayisi ve kazanma orani
- Portfoy egrisi bazinda en buyuk dusus
- Test doneminin ilk ve ikinci yarisinin ayri getirileri
- iPhone ekraninda sanal islem gecmisi

## Kurulum
Mevcut depoda sadece `sim.py`, `README.md`, `docs/index.html` dosyalarini V4 ile degistirin. `scan.py`, `symbols.txt`, `requirements.txt`, `.github/workflows/scan.yml` V3 ile aynidir. **`docs/paper_state.json` ve `docs/data.json` dosyalarini silmeyin.** Actions > BIST V3 tarama ve sanal portfoy > Run workflow. Basarili calistiginda `docs/sim.json` V4 raporuyla yenilenir. iPhone'daki ayni GitHub Pages adresini acip Yenile'ye basin.

## Sinirlar
- Gercek emir gondermez. Veri kaynagi resmi olmayan Yahoo Finance'dir; gecikebilir veya eksik olabilir.
- Gecmis testler yalnizca 3 hissede, ayni tarihsel veriler uzerinde yapilir. Gelecek performans garantisi yoktur; ayri bir ileriye donuk dogrulama degildir.
- Komisyon her alis/satista varsayimsal %0,1; kayma, vergi, temettu nakit akisi, faiz, enflasyon dahil degildir.
- Al-tut karsilastirmasi %10 hisse/%90 nakit varsayar; hissede %100 al-tut getirisi degildir.
- Ilk/ikinci donem getirileri ayni portfoy egrisinin bolumleridir; parametreler donemlere gore optimize edilmemistir.
- Sanal portfoy ilk baslatildigi tarihten itibaren ilerler. Public GitHub Pages'de gorunur; gercek hesap bilgisi girmeyin.
