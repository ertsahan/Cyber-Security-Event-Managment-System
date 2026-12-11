<div align="center">

# 🛡️ Siber Güvenlik Olay Yönetim Sistemi

### Cyber Security Event Management System

*Varlıkları, zafiyetleri ve güvenlik olaylarını nesne yönelimli mimari ve kurumsal tasarım desenleriyle tek çatı altında yöneten simülasyon.*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OOP](https://img.shields.io/badge/Paradigma-OOP%20%26%20Design%20Patterns-8A2BE2?style=for-the-badge)
![Tests](https://img.shields.io/badge/Testler-unittest%20%2F%20pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Simulation](https://img.shields.io/badge/Veri-Simülasyon-success?style=for-the-badge)

**Hitit Üniversitesi · Nesne Yönelimli Programlama (NYP) Dersi Dönem Projesi**

</div>

---

## 📖 Proje Hakkında

Bu proje, bir kurumun bilişim varlıklarını, bu varlıklardaki güvenlik zafiyetlerini ve yaşanan siber güvenlik olaylarını modüler bir yapıda yöneten nesne yönelimli bir sistem simülasyonudur. Her modül bağımsız katmanlı mimarisiyle geliştirilmiş ve `main.py` üzerinden ortak bir güvenlik operasyon akışında birleştirilmiştir.

> ⚠️ **Not:** Projede gerçek bir ağ taraması veya saldırı yapılmaz. Tüm veriler **simülasyondur** ve eğitim amaçlıdır.

### 🎯 Amaç

- **Soyutlama (`ABC`)**, **kalıtım**, **kapsülleme** ve **çok biçimliliği** gerçekçi bir senaryoda uygulamak
- Her modülde katmanlı yapı (`base`, `implementations`, `repositories`, `services`, `exceptions`) kurmak
- **Repository**, **Service Layer**, **Factory**, **Unit of Work**, **Dependency Injection**, **Cancellation Token** ve **Facade/Coordinator** gibi tasarım desenlerini kullanmak
- Modüller arası iş kuralları ve ortak entegrasyon akışı (`main.py`) oluşturmak

---

## 🧩 Modüller ve Sınıf Hiyerarşileri

| # | Modül | Sorumluluk | Geliştirici | Klasör |
|:-:|-------|------------|-------------|--------|
| 1 | 🖥️ **Varlık Yönetimi** (`asset`) | Sunucu, iş istasyonu ve ağ cihazı envanteri, kritiklik, risk ve izolasyon | **Akif BASAN** | `app/module_1` |
| 2 | 🐞 **Zafiyet Yönetimi** (`vulnerability`) | Zafiyet kayıtları, önem/risk puanı, durum geçişi ve işlem geri alma | **Ertuğrul ŞAHAN** | `app/module_2` |
| 3 | 🚨 **Olay Yönetimi** (`incident`) | Güvenlik olayları, önceliklendirme, yaşam döngüsü ve JSON kalıcılığı | **Cuma TÜRK** | `app/module_3` |

### Sınıf Hiyerarşileri

| Modül | Soyut Sınıf (`ABC`) | Somut Alt Sınıflar |
|-------|---------------------|--------------------|
| **Modül 1 · Varlık** | `AssetBase` | `ServerAsset`, `WorkstationAsset`, `NetworkDeviceAsset` |
| **Modül 2 · Zafiyet** | `VulnerabilityBase` | `SoftwareVulnerability`, `ConfigurationVulnerability`, `WeakPasswordVulnerability` |
| **Modül 3 · Olay** | `IncidentBase` | `MalwareIncident`, `PhishingIncident`, `UnauthorizedAccessIncident` |

---

## 🎨 Modüllere Göre Kullanılan Tasarım Desenleri

Projedeki her modül kendi sorumluluk alanına uygun nesne yönelimli tasarım desenleri ile kurgulanmıştır:

### 1️⃣ Modül 1 — Varlık Yönetimi (`app/module_1`) · *Akif BASAN*

| Desen / Yaklaşım | Uygulandığı Yapı | Açıklama |
|---|---|---|
| **Repository Pattern** | `AssetRepository` | Varlıkların bellek içi sözlükte (`_assets`) saklanması, ID ile erişim, ekleme/silme/güncelleme ve kritiklik-durum filtreleme işlemlerini iş mantığından ayırır. |
| **Service Layer & Dependency Injection** | `AssetService` | Constructor üzerinden `AssetRepository` alır. Varlık izolasyonu (`isolate_asset`), tekrar aktifleştirme (`restore_asset`), birim bazlı raporlama ve `retired` varlığın izole edilmesini engelleme gibi iş kurallarını yönetir. |
| **Factory Method (`@classmethod`)** | `AssetBase.from_dict()`, `AssetBase.from_dict_list()` | Sözlük veya sözlük listesinden doğrudan ilgili somut varlık nesnelerini (`ServerAsset`, `WorkstationAsset`, `NetworkDeviceAsset`) üretir. |
| **Template / Polymorphism** | `AssetBase` (`calcute_risk_score`, `get_asset_type`) | Soyut metotlar her alt sınıfta varlık türüne ve durumuna (`active`, `isolated`, `retired`) göre farklı risk puanı hesaplar. |
| **Encapsulation & Validation** | `@property`, `@staticmethod` (`validate_ip`, `validate_criticality`) | Python `ipaddress` modülü ile IP doğrulaması ve kritiklik/durum kontrollerini nesne sınırları içinde zorunlu kılar. |

---

### 2️⃣ Modül 2 — Zafiyet Yönetimi (`app/module_2`) · *Ertuğrul ŞAHAN*

| Desen / Yaklaşım | Uygulandığı Yapı | Açıklama |
|---|---|---|
| **Simple Factory Pattern** | `VulnerabilityFactory`, `ExceptionFactory` | `VulnerabilityType` ve `ExceptionType` enum değerlerine göre uygun zafiyet veya özel istisna sınıfını merkezi olarak üretir. `__new__` metodu ile doğrudan örneklenmeleri engellenmiştir (`@final`). |
| **Unit of Work Pattern** | `AbstractUnitOfWork`, `UnitOfWork` | Değişiklikleri `save_changes_async()` ile `deepcopy` tabanlı anlık görüntü (snapshot) olarak kaydeder; hata veya iptal durumunda `rollback_async()` ile verileri son kararlı duruma geri döndürür. |
| **Repository Pattern & Özelleşmiş Alt Repository'ler** | `AbstractVulnerabilityRepositoryBase`, `VulnerabilityRepositoryBase`, `SoftwareVulnerabilityRepository`, `ConfigurationVulnerabilityRepository`, `WeakPasswordVulnerabilityRepository` | Temel asenkron CRUD işlemlerini `asyncio.Lock` ile güvenli şekilde yürütür; alt repository'ler ise yazılıma, yapılandırma yoluna veya yetkili hesaplara özel sorgular sunar. |
| **Service Layer & Dependency Injection** | `AbstractVulnerabilityService`, `VulnerabilityService` ve türev servisler | Soyut sözleşme (`AbstractUnitOfWork`) üzerinden çalışır; hata anında otomatik rollback başlatır ve özet güvenlik raporu üretir. |
| **Cancellation Token Pattern** | `CancellationToken` | Asenkron işlemlerde dışarıdan iptal sinyali (`cancel()`, `raise_if_cancelled()`) göndererek işlemin kontrollü biçimde durdurulmasını sağlar. |
| **Abstract Interface Segregation** | `base/abstract/` altındaki soyut sınıflar | Repository, Service ve UnitOfWork katmanları soyut arayüzlerle birbirinden ayrılmıştır. |
| **Domain Exception Hierarchy & Enum** | `VulnerabilityException` alt sınıfları, `VulnerabilityStatus`, `VulnerabilityType`, `ExceptionType` | `str, Enum` tabanlı tip güvenli durum/tür yönetimi ve anlamlı özel hata hiyerarşisi sağlar. |

---

### 3️⃣ Modül 3 — Olay Yönetimi (`app/module_3`) · *Cuma TÜRK*

| Desen / Yaklaşım | Uygulandığı Yapı | Açıklama |
|---|---|---|
| **Repository Pattern & JSON Persistence** | `IncidentRepository` | Olayları bellek içi listede tutar, ID ile sorgulama (`get_incident_by_id`) ve silme işlemlerinin yanında `save_to_json()` / `load_from_json()` metotlarıyla olayların JSON dosyasına kalıcı olarak kaydedilip geri yüklenmesini sağlar. |
| **Service Layer & Dependency Injection** | `IncidentService` | Constructor üzerinden `IncidentRepository` alır. Olay yaşam döngüsü (`new` → `investigating` → `contained` → `closed`), kapanmış olayın değiştirilmesini engelleme, açık olay listeleme, tür dağılımı istatistiği ve ortalama kapatma süresi (`calculate_average_closure_time`) hesaplama kurallarını uygular. |
| **Polymorphism (Çok Biçimli Önceliklendirme)** | `IncidentBase` (`calculate_priority`, `get_details`, `to_dict`) | Her olay alt sınıfı önceliği kendi alanlarına göre hesaplar: `MalwareIncident` (`ThreatLevelStatus` ile), `PhishingIncident` (`has_suspicious_link` ile), `UnauthorizedAccessIncident` (`is_authorized` ve `attempt_count` ile). |
| **Serialization / Deserialization** | `to_dict()` + `IncidentType` Enum | `IncidentBase.to_dict()` ortak alanları dışa aktarır, alt sınıflar `super().to_dict()` ile kendi alanlarını ekler; `load_from_json()` ise `IncidentType` enum eşlemesiyle uygun alt sınıfı yeniden oluşturur. |
| **Custom Domain Exceptions** | `InvalidIncidentError`, `IncidentNotFoundError`, `IncidentAlreadyClosedError` | Geçersiz olay tipi, bulunamayan kayıt ve kapatılmış olaya tekrar müdahale durumlarını yakalar. |

---

### 🔗 Ortak Entegrasyon Katmanı (`main.py`)

`main.py` dosyası, mevcut modül dosyalarına ve mimarisine dokunmadan **Facade / Coordinator Pattern** yaklaşımıyla `SecurityOperationsCenter` sınıfını kullanır:

```mermaid
flowchart LR
    A["🖥️ Varlık Envanteri<br/>(Modül 1 · AssetService)"] --> B["🐞 Varlık Doğrulamalı Zafiyet<br/>(Modül 2 · VulnerabilityService + UoW)"]
    B --> C["🚨 Birleşik Olay Önceliklendirme<br/>(Modül 3 · IncidentService)"]
    C --> D["🛡️ Müdahale & İzolasyon<br/>(İzole Et + Zafiyeti Kapat + Olayı Kapat)"]
    D --> E["📊 Ortak Güvenlik Panosu<br/>(3 Modül Korelasyon Raporu)"]
```

1. **Varlık Doğrulama Kuralı**: Modül 1 envanterinde kayıtlı olmayan veya `retired` durumundaki bir varlık için Modül 2'de zafiyet açılamaz ve Modül 3'te olay başlatılamaz.
2. **Birleşik Öncelik Hesabı**: Modül 3'ün hesapladığı temel olay önceliği; varlığın kritikliği (Modül 1) ve açık zafiyetlerin risk puanı (Modül 2) ile birlikte yükseltilir.
3. **Uçtan Uca Müdahale Akışı**: Kritik olaylarda varlık izole edilir (`isolate_asset`), ilişkili zafiyetler `FIXED` durumuna çekilir ve olay `closed` olarak kapatılır.

---

## 📁 Klasör Yapısı

```text
Cyber-Security-Event-Managment-System/
├── app/
│   ├── __init__.py
│   ├── module_1/                      # Varlık Yönetimi (Akif BASAN)
│   │   ├── base/
│   │   │   └── asset_base.py
│   │   ├── implementations/
│   │   │   ├── server_asset.py
│   │   │   ├── workstation_asset.py
│   │   │   └── network_device_asset.py
│   │   ├── repositories/
│   │   │   └── asset_repository.py
│   │   ├── services/
│   │   │   └── asset_service.py
│   │   ├── demo.py
│   │   └── tests/
│   │       └── test_asset.py
│   ├── module_2/                      # Zafiyet Yönetimi (Ertuğrul ŞAHAN)
│   │   ├── UnitOfWork/
│   │   │   ├── abstract/AbstractUnitOfWork.py
│   │   │   ├── concrete/UnitOfWork.py
│   │   │   └── CancellationToken.py
│   │   ├── base/
│   │   │   ├── abstract/
│   │   │   └── concretes/
│   │   ├── exceptions/
│   │   ├── implementations/
│   │   ├── repositories/
│   │   ├── services/
│   │   └── demo.py
│   └── module_3/                      # Olay Yönetimi (Cuma TÜRK)
│       ├── base/IncidentBase.py
│       ├── exceptions/
│       ├── implementations/
│       ├── repositories/IncidentRepository.py
│       ├── services/IncidentService.py
│       ├── demo.py
│       └── tests/
│           └── test_module_3.py
├── main.py                            # 3 modülü ortak kullanan entegrasyon ve sunum dosyası
├── incidents.json
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Kurulum

**Gereksinimler**
- Python 3.10 veya üzeri
- Git

```bash
# 1. Sanal ortam oluştur (isteğe bağlı)
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 2. Bağımlılıkları yükle (opsiyonel; proje standart kütüphane ağırlıklıdır)
pip install -r requirements.txt
```

---

## ▶️ Çalıştırma

**Tüm modülleri ortak çalıştıran ana sunum ve yönetim arayüzü:**

```bash
# İnteraktif sunum ve canlı yönetim menüsü
python main.py

# 3 modülün uçtan uca entegrasyon senaryosunu tek seferde çalıştırma
python main.py --auto
```

**Modül 2 tekil sunum demosu:**

```bash
python app/module_2/demo.py
python app/module_2/demo.py --auto
```

---

## 🧪 Testler

```bash
# Modül 1 testleri
python -m unittest app/module_1/tests/test_asset.py -v
```

### Modül Bazında Test Kapsamı

| Modül | Test Başlıkları |
|-------|-----------------|
| 🖥️ **Modül 1 · Varlık** | Varlık oluşturma · Geçersiz IP biçimi · İzolasyon ve geri yükleme · `from_dict` / `from_dict_list` · Risk puanı · Repository CRUD |
| 🚨 **Modül 3 · Olay** | Malware / Phishing / UnauthorizedAccess oluşturma · Öncelik hesabı · Durum geçişleri ve `IncidentAlreadyClosedError` · JSON kaydetme |

---

## 👥 Ekip

| Üye | Modül | Sorumluluk | GitHub |
|-----|-------|------------|--------|
| **Akif BASAN** | Modül 1 | Varlık Yönetimi (`app/module_1`) | [@akifbasan19](https://github.com/akifbasan19) |
| **Ertuğrul ŞAHAN** | Modül 2 | Zafiyet Yönetimi (`app/module_2`) | [@ertsahan](https://github.com/ertsahan) |
| **Cuma TÜRK** | Modül 3 | Olay Yönetimi (`app/module_3`) | [@cumaturk1038](https://github.com/cumaturk1038) |

---

## ✅ İlerleme Durumu

- [x] Repo ve modül mimarisi oluşturuldu
- [x] Modül 1: Varlık Yönetimi (*Akif BASAN*)
- [x] Modül 2: Zafiyet Yönetimi (*Ertuğrul ŞAHAN*)
- [x] Modül 3: Olay Yönetimi (*Cuma TÜRK*)
- [x] Modüller arası ortak entegrasyon (`main.py`)
- [x] Birim testleri ve demolar
- [x] Tasarım desenleri dokümantasyonu (`README.md`)

---

<div align="center">

**Hitit Üniversitesi · NYP Dönem Projesi · 2026**

</div>
