# BIST AI Trader V3

V2 teknik tarama korunur. V3: 100.000 TL **sanal** portfoy (THYAO, ASELS, GARAN), tek-hisse geriye donuk performans testi, varsayimsal %0,1 komisyon ve %10 pozisyon limiti. RSI, MACD, MA20/50 izleme sinyalleri. **Gercek emir yoktur.**

## Mevcut GitHub deponuzu guncelleyin
Kokte `scan.py`, `sim.py`, `symbols.txt`, `requirements.txt`, `README.md`; `docs/index.html`; `.github/workflows/scan.yml` dosyalarini yerlestirin. `docs/data.json` dosyasini silmeyin. Actions > BIST V3 tarama ve sanal portfoy > Run workflow > main. Basariliysa `docs/sim.json` ve `docs/paper_state.json` olusur. GitHub Pages ayari `main /docs` olarak kalir.

## Onemli sinirlar
- Ilk calistirmada sanal portfoy **100.000 TL nakitle bugun baslar**; gecmise donuk islemler sanal portfoye eklenmez. Ayrica ayri tarihsel tek-hisse testleri hesaplanir.
- Gecmis test sinyali onceki kapanista, sanal dolum ertesi acilista; %0,1 komisyon varsayimi. Kayma, vergi, nakit temettu ve gercek emir kosullari dahil degil.
- Stop/kar alma sinyalleri kapanis esaslidir; ani dususlerde koruma garantisi yoktur. Gercek stop emri verilmez.
- Manuel sembol listesi resmi BIST100 listesi degildir. Yahoo Finance verileri gecikebilir veya kesilebilir.
- Public GitHub Pages nedeniyle sanal raporlar herkese aciktir. Gercek portfoy, hesap, API anahtari koymayin.
- GitHub Actions planli calismalari gecikebilir, atlanabilir veya durdurulabilir. Kesintisiz 7/24 garantisi yoktur.
