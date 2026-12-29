# BIST AI Trader V2

Bu uygulama **gercek emir gondermez**. Yahoo Finance/yfinance ucretsiz resmi olmayan ve gecikmeli olabilen fiyatlariyla gunluk kapanmis mumlarda RSI(14), MACD(12,26,9), MA20/MA50 ve izleme sinyali hesaplar. Ornek stop (%5) ve hedef (%10) emir degildir. Sanal portfoy ve backtest bu pakette henuz uygulanmamistir.

## Mevcut GitHub deponuzu guncelleyin
1. `scan.py`, `requirements.txt`, `README.md` dosyalarini deponun kokunde **degistirin**.
2. `symbols.txt` dosyasini kok dizine ekleyin. Bu dosya **manuel izleme listesidir**, tam ve resmi guncel BIST 100 listesi degildir. Resmi endeks listesiyle donemsel olarak guncelleyin.
3. `docs/index.html` ve `.github/workflows/scan.yml` dosyalarini kendi klasorlerinde degistirin. Mevcut `docs/data.json` dosyasini silmeniz gerekmez.
4. Actions > BIST V2 otomatik tarama > Run workflow > main ile test edin. Yesil tik ve docs/data.json guncellenmesi gerekir.
5. GitHub Pages ayariniz zaten main /docs oldugundan iPhone'daki ayni adresi kullanin. Safari'de Yenile'ye basin.

GitHub Actions hafta ici UTC 06:17-16:17 saatleri arasinda saatlik tetikleme dener; gecikebilir veya atlanabilir. Bir tarama cok sayida sembolde veri servisince kisitlanabilir. Panel herkese aciktir: gizli hesap bilgisi koymayin.
