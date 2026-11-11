<div align="center">

# 🛡️ Siber Güvenlik Olay Yönetim Sistemi

### Cyber Security Incident Management System

*Varlıkları, zafiyetleri, güvenlik olaylarını ve müdahale süreçlerini tek çatı altında takip eden nesne yönelimli simülasyon.*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OOP](https://img.shields.io/badge/Paradigma-OOP-8A2BE2?style=for-the-badge)
![Tests](https://img.shields.io/badge/Testler-pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Status](https://img.shields.io/badge/Durum-Geliştiriliyor-orange?style=for-the-badge)
![Simulation](https://img.shields.io/badge/Veri-Simülasyon-success?style=for-the-badge)

**Hitit Üniversitesi · Nesne Yönelimli Programlama (NYP) Dersi Dönem Projesi**

</div>

---

## 📖 Proje Hakkında

Bu proje, bir kurumun bilişim varlıklarını, bu varlıklardaki zafiyetleri, yaşanan güvenlik olaylarını ve olaylara karşı yürütülen müdahale görevlerini yöneten bir sistemin simülasyonudur.

> ⚠️ **Not:** Projede gerçek bir ağ taraması veya saldırı yapılmaz. Tüm veriler **simülasyondur** ve eğitim amaçlıdır.

### 🎯 Amaç

- **Soyut sınıf**, **kalıtım**, **kapsülleme** ve **çok biçimliliği** birlikte kullanmak
- Her modülde bir **base class** ve **alt sınıf hiyerarşisi** kurmak
- Modüller arası etkileşim tasarlamak
- Test yazma, belgelendirme ve kod organizasyonu pratiği yapmak

---

## 🧩 Modüller

| # | Modül | Sorumluluk | Klasör |
|:-:|-------|------------|--------|
| 1 | 🖥️ **Varlık Yönetimi** (`asset`) | Sunucu, bilgisayar ve ağ cihazı envanteri, kritiklik ve izolasyon | `app/modules/module_1` |
| 2 | 🐞 **Zafiyet Yönetimi** (`vulnerability`) | Zafiyetler, önem dereceleri ve giderilme süreci | `app/modules/module_2` |
| 3 | 🚨 **Olay Yönetimi** (`incident`) | Güvenlik olaylarının kaydı, önceliği ve yaşam döngüsü | `app/modules/module_3` |
| 4 | 🛠️ **Müdahale Yönetimi** (`response`) | Müdahale görevleri, sorumlular ve sonuçlar | `app/modules/module_4` |

### Sınıf Hiyerarşileri

| Modül | Soyut Sınıf | Alt Sınıflar |
|-------|-------------|--------------|
| Varlık | `AssetBase` | `ServerAsset`, `WorkstationAsset`, `NetworkDeviceAsset` |
| Zafiyet | `VulnerabilityBase` | `SoftwareVulnerability`, `ConfigurationVulnerability`, `WeakPasswordVulnerability` |
| Olay | `IncidentBase` | `MalwareIncident`, `PhishingIncident`, `UnauthorizedAccessIncident` |
| Müdahale | `ResponseActionBase` | `ContainmentAction`, `EradicationAction`, `RecoveryAction` |

---

## 🔗 Modüller Arası Akış

`main.py` aşağıdaki uçtan uca senaryoyu çalıştırır:

```mermaid
flowchart LR
    A["🖥️ Varlık envantere eklenir<br/>(asset)"] --> B["🐞 Varlık için zafiyet açılır<br/>(vulnerability)"]
    B --> C["🚨 Olay önceliği varlık kritikliğine göre hesaplanır<br/>(incident)"]
    C --> D["🛠️ Müdahale tamamlanır, olay kapanır<br/>(response)"]
    D -. gerekirse .-> E["🔒 Varlık izole edilir"]
```

1. Varlık envantere eklenir.
2. Bu varlık için zafiyet kaydı açılır. **Olmayan varlığa kayıt açılamaz.**
3. Olay önceliği, varlığın **kritikliği** dikkate alınarak hesaplanır.
4. Müdahale görevi tamamlanınca olay kapatılır, gerekirse varlık **izole** edilir.

---

## 🏗️ Mimari

Her modül aynı katmanlı yapıyı izler:

```
┌──────────────────────────────────────────┐
│  demo.py / main.py     →  Çalıştırma     │
├──────────────────────────────────────────┤
│  Servis Sınıfı         →  İş kuralları   │
├──────────────────────────────────────────┤
│  Alt Sınıflar          →  Somut türler   │
├──────────────────────────────────────────┤
│  Base Class (ABC)      →  Soyut sözleşme │
├──────────────────────────────────────────┤
│  Repository            →  Veri yönetimi  │
└──────────────────────────────────────────┘
```

### Kullanılan OOP Kavramları

| Kavram | Projedeki Karşılığı |
|--------|---------------------|
| **Soyutlama** | `abc.ABC` ve `@abstractmethod` ile tanımlanan base class'lar |
| **Kalıtım** | Alt sınıfların base class'tan türemesi |
| **Kapsülleme** | `_özellik` alanları, `@property` ve setter ile doğrulama |
| **Çok biçimlilik** | Aynı metodun alt sınıflarda farklı davranması |
| **Metot türleri** | Örnek metot, `@classmethod`, `@staticmethod` |
| **Hata yönetimi** | Geçersiz girişlerde anlamlı exception'lar |

---

## 📁 Klasör Yapısı

```
.
├── app/
│   ├── __init__.py
│   └── modules/
│       ├── __init__.py
│       ├── module_1/                  # Varlık Yönetimi
│       │   ├── __init__.py
│       │   ├── base.py                # Soyut sınıf
│       │   ├── implementations.py     # Alt sınıflar + servis
│       │   ├── repository.py          # Veri katmanı
│       │   ├── demo.py                # Modül demosu
│       │   └── tests/
│       │       └── test_module_1.py
│       ├── module_2/                  # Zafiyet Yönetimi
│       ├── module_3/                  # Olay Yönetimi
│       └── module_4/                  # Müdahale Yönetimi
├── main.py                            # Modüller arası entegrasyon senaryosu
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Kurulum

**Gereksinimler**

- Python 3.10 veya üzeri
- Git

**Adımlar**

```bash
# 1. Repoyu klonla
git clone https://github.com/KULLANICI_ADI/REPO_ADI.git
cd REPO_ADI

# 2. Sanal ortam oluştur (önerilir)
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Bağımlılıkları yükle
pip install -r requirements.txt
```

### 📦 Bağımlılıklar

| Paket | Kullanım Amacı |
|-------|----------------|
| `pytest` | Test çalıştırma |

> Proje başka dış kütüphane gerektirmez, diğer her şey Python standart kütüphanesindendir. Yeni bağımlılık eklendikçe bu tablo güncellenmelidir.

---

## ▶️ Çalıştırma

**Tüm modülleri içeren entegrasyon senaryosu:**

```bash
python main.py
```

**Tek bir modülün demosu:**

```bash
python -m app.modules.module_1.demo
python -m app.modules.module_2.demo
python -m app.modules.module_3.demo
python -m app.modules.module_4.demo
```

---

## 🧪 Testler

```bash
# Tüm testler
pytest

# Ayrıntılı çıktı
pytest -v

# Tek modülün testleri
pytest app/modules/module_1/tests/test_module_1.py
```

### Modül Bazında Test Kapsamı

| Modül | Test Başlıkları |
|-------|-----------------|
| 🖥️ Varlık | Varlık oluşturma · Geçersiz IP biçimi · İzolasyon durumu · Repository |
| 🐞 Zafiyet | Zafiyet oluşturma · Geçersiz puan (0–10 dışı) · Durum geçişi · Repository |
| 🚨 Olay | Olay oluşturma · Durum geçişi · Öncelik hesabı · Repository |
| 🛠️ Müdahale | Görev oluşturma · Durum geçişi · İş yükü hesabı · Repository |

---

## 👥 Ekip

| Üye | Modül | GitHub |
|-----|-------|--------|
| Ad Soyad | Modül 1 · Varlık Yönetimi | [@kullanici1](https://github.com/kullanici1) |
| Ad Soyad | Modül 2 · Zafiyet Yönetimi | [@kullanici2](https://github.com/kullanici2) |
| Ad Soyad | Modül 3 · Olay Yönetimi | [@kullanici3](https://github.com/kullanici3) |
| Ad Soyad | Modül 4 · Müdahale Yönetimi | [@kullanici4](https://github.com/kullanici4) |

---

## 🗓️ Proje Takvimi

| Tarih | Aşama |
|-------|-------|
| 11 Kasım 2026 | 🚀 Proje başlangıcı |
| 10 Aralık 2026, 23.59 | 📤 Son teslim (repo herkese açık yapılır) |
| 11, 14, 18, 21, 25 Aralık 2026 | 🎤 Sunumlar |

---

## ✅ İlerleme Durumu

- [x] Repo oluşturuldu
- [ ] Klasör iskeleti
- [ ] Modül 1: Varlık Yönetimi
- [ ] Modül 2: Zafiyet Yönetimi
- [ ] Modül 3: Olay Yönetimi
- [ ] Modül 4: Müdahale Yönetimi
- [ ] Modüller arası entegrasyon (`main.py`)
- [ ] Testler
- [ ] README son hali
- [ ] Son kontrol ve teslim

---

## 📝 Notlar

- Tüm veriler simülasyondur, gerçek ağ taraması yapılmaz.
- Her ekip üyesi kendi GitHub hesabıyla commit atar.
- Son tesliminden sonra kod üzerinde değişiklik yapılmaz.

<div align="center">

**Hitit Üniversitesi · NYP Dönem Projesi · 2026**

</div>
