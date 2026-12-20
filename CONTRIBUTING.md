# umran-kulliyati Katkı ve Alıntı Doğrulama Rehberi

`umran-kulliyati`, Sosyoloji 101'den ileri kuramlara, İbn Haldun'un umran ilminden Türk sosyoloji geleneğine ve algoritmik topluma uzanan açık kaynaklı bir başvuru külliyatıdır. Her türlü yapıcı katkıya — yeni alıntılara, kavramsal düzeltmelere, kaynak doğrulamalarına, bölüm genişletmelerine ve araç iyileştirmelerine — açıktır.

---

## 1. Alıntı Doğrulama İlkeleri

Külliyatın en temel kalite ölçütü **kaynak dürüstlüğüdür**. Yeni bir alıntı veya kuramsal not eklerken şu kurallara uyulması beklenir:

1. **Kaynak Zorunluluğu:** Her yeni alıntıda **yazar**, **eser adı** ve **ilk yayın yılı** yer almalıdır.
2. **Alıntı Türü Ayrımı (`tur`):**
   - `dogrudan_ceviri`: Birincil metinden doğrudan çeviri veya yaygın akademik Türkçe aktarım.
   - `kavramsal_aktarim`: Birincil metindeki bir pasajın anlamını koruyarak Türkçeye yakın aktarımı.
   - `kavramsal_ozet`: Doğrudan cümle olmayan, düşünürün veya geleneğin temel tezini özetleyen ifade.
3. **Mit Düzeltme Önceliği:** Sosyal medyada ve popüler kültürde yanlış kişilere atfedilen veya bağlamından koparılan sözler (ör. İbn Haldun'a mal edilen *"Coğrafya kaderdir"* kalıbı ya da Weber'e atfedilen Clifford Geertz'in *"anlam ağları"* formülasyonu), `not` alanında ve ilgili bölümdeki **Doğruluk Notu** içinde gerçek kaynağına bağlanmalıdır.
4. **Çeviri Şeffaflığı:** Yabancı dillerden yapılan doğrudan çevirilerde, mümkünse özgün dildeki metin veya anahtar terim `not` alanına eklenmelidir.

---

## 2. Veri Şemaları

### `veri/alintilar.json`

Her kayıt şu şemaya uymalıdır:

```json
{
  "id": "yazar-yil-sira",
  "yazar": "Düşünür Adı",
  "eser": "Eser Adı",
  "yil": 1959,
  "tur": "dogrudan_ceviri",
  "etiketler": ["etiket-1", "etiket-2"],
  "metin": "Alıntı metni.",
  "not": "Özgün metin, bağlam veya doğruluk notu."
}
```

- `id`: Küçük harf, ASCII karakterler, tire ile ayrılmış benzersiz kimlik (ör. `haldun-1377-01`).
- `tur`: Yalnızca `dogrudan_ceviri`, `kavramsal_aktarim` veya `kavramsal_ozet`.
- `etiketler`: Küçük harf, Türkçe ASCII uyumlu (tireli) etiketler.

### `veri/kuramcilar.yaml`

```yaml
- id: dusunur-adi
  ad: Düşünür Adı
  donem: "1858-1917"
  ekol: Ekol / Yaklaşım
  cekirdek_kavramlar:
    - kavram_1
    - kavram_2
  bas_yapitlar:
    - "Eser Adı (Yıl)"
```

---

## 3. Pull Request (PR) Süreci

1. Depoyu fork'layın ve açıklayıcı bir dal (branch) açın:
   ```bash
   git checkout -b docs/yeni-alinti-veya-konu
   ```
2. Değişikliklerinizi yaptıktan sonra veri dosyalarını doğrulayın:
   ```bash
   python araclar/alinti_sorgula.py --istatistik
   ```
3. Commit mesajlarında kısa ve anlaşılır önekler kullanın:
   - `docs:` Bölüm, README veya kavramsal metin ekleme/düzeltme
   - `data:` `veri/` altındaki JSON/YAML güncellemeleri
   - `feat:` `araclar/` altında yeni CLI özelliği
   - `fix:` Hata, yazım veya kaynak/atıf düzeltmesi
4. PR açıklamasında eklediğiniz alıntının birincil kaynağını ve varsa doğruluk notunu belirtin.

---

## 4. Lisans Onayı

Katkıda bulunarak metin içeriklerinizin **CC BY-SA 4.0**, kod katkılarınızın ise **MIT Lisansı** altında yayımlanmasını kabul etmiş olursunuz.
