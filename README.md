# BIST AI Trader: iPhone izleme paneli

**Gercek emir gondermez.** Yalnizca ucretsiz, resmi olmayan Yahoo Finance verileriyle gunluk 20/50 ortalama kesisim sinyali uretir. Is Yatirim hesabiniza baglanmaz. Bu strateji backtest edilmemistir. Sinyaller gecikmeli olabilir; islem tavsiyesi degildir.

## Kurulum (GitHub hesabiyla, iPhone Safari uzerinden de yapilabilir)
1. GitHub'da yeni **public** repository olusturun. Bu klasordeki dosyalari, `.github/workflows/scan.yml` dahil, ayni klasor yapisiyla yukleyin. Hesap bilgisi, sifre veya gercek portfoy bilgisi koymayin.
2. Repo > **Actions** > **BIST otomatik tarama** > **Run workflow** ile ilk taramayi elle baslatin. `docs/data.json` olusmali.
3. Repo > **Settings** > **Pages** > **Deploy from a branch** > `main` / `docs` > **Save**. Site adresiniz `https://KULLANICI.github.io/REPO/` olur.
4. iPhone Safari'de siteyi acin, **Paylas > Ana Ekrana Ekle** secin.
5. Tarama zamanlamasi `scan.yml` icindedir: hafta ici UTC 06:17-16:17 saatleri arasinda saatlik tetikleme (Istanbul 09:17-19:17). Borsa disi saatlerde de yeni emir yoktur. GitHub gecikebilir, calismayi atlayabilir veya etkin olmayan depoda zamanlamayi durdurabilir. **Kesintisiz 7/24 garantisi yoktur.**

Not: GitHub Pages public oldugundan paneldeki sinyaller herkese aciktir. Bu nedenle sadece halka acik hisse sinyalleri yayinlanir, portfoy veya kimlik bilgileri bulunmaz.
