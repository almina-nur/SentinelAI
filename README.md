
# SentinelAI - AI-Powered Cybersecurity Analyst

Güvenlik operasyon merkezlerinde (SOC) analistlerin günde binlerce log arasında kaybolmasını engellemek ve yanlış alarm (False Positive) yorgunluğunu azaltmak için geliştirilmiş, yapay zeka destekli bir log analiz ve tehdit tespit platformu prototipi.

## Projenin Mühendislik Hikayesi (Neden Yaptım?)

Güvenlik sistemlerinde "her şeyi yapay zekaya bırakmak" büyük bir risktir (halüsinasyon, yanlış alarmlar). Bu projede **Hibrit (Kural + ML)** mimarisi benimsenmiştir:
- **ML Katmanı:** Anomali tespiti için Isolation Forest ve PyTorch kullanılmıştır.
- **Kural Katmanı:** Tehdit sınıflandırması (MITRE ATT&CK) deterministik Python kuralları ile yapılır. Böylece LLM'in ürettiği metinlerin sistemin aksiyonlarını (örneğin IP bloklama) etkilemesi engellenmiştir.
- **AI & RAG:** Analiste rapor sunarken LLM'den faydalanılır ancak aksiyon önerileri (SOC Playbook) sabit kurallara dayanır.

## Öne Çıkan Başarılar ve Metrikler

- **Yanlış Alarm Optimizasyonu:** Başlangıçta "Gece girişi" kuralı 261 yanlış alarm üretirken, kullanıcı davranış analitiği (baseline) eklenerek bu sayı **12'ye** düşürüldü.
- **Model Performansı:** Test veri setinde (2100 log) **Precision: 0.893**, **Recall: 1.000** ve **F1-Score: 0.943** elde edildi.

## Mimari ve Veri Akışı

```mermaid
%%{init: {'flowchart': {'curve': 'linear', 'nodeSpacing': 20, 'rankSpacing': 30}, 'theme': 'base', 'themeVariables': { 'primaryColor': '#1f2937', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#4b5563', 'lineColor': '#9ca3af'}}}%%
graph LR
    A["Loglar"] --> B["Parser"]
    B --> C{"Anomali"}
    
    C -->|ML| D["Skor"]
    C -->|Normal| E["Temiz"]
    
    D --> F["Kural Motoru"]
    F --> G["MITRE"]
    
    G --> J("RAG/LLM")
    J --> K["Rapor"]
    K --> L["Dashboard"]
    K --> M["FastAPI"]
    
    classDef default fill:#1f2937,stroke:#4b5563,stroke-width:1px,color:#fff,font-size:12px;
    classDef input fill:#064e3b,stroke:#059669,stroke-width:1px,color:#fff,font-size:12px;
    classDef output fill:#1e3a8a,stroke:#3b82f6,stroke-width:1px,color:#fff,font-size:12px;
    
    class A input;
    class L,M output;
```

## Klasör Yapısı

```text
SentinelAI/
├── notebooks/          # 5 aşamalı geliştirme süreci (Parser, Anomaly, RAG, Dashboard, Full-Stack)
├── reports/            # Model değerlendirme ve kod inceleme (code review) raporları
├── app.py              # Streamlit Dashboard Arayüzü
├── api.py              # FastAPI Backend Servisi
├── Dockerfile          # Konteyner yapılandırması
├── requirements.txt    # Bağımlılıklar
└── README.md
```

## Kurulum ve Çalıştırma

### Panel

```sh
python -m pip install -r requirements-dashboard.txt
streamlit run app.py
```

Panel ilk açılışta [kurgusal örnek kayıtları](examples/classified_logs.csv) gösterir. Kendi sınıflandırılmış CSV veya Parquet dosyan için `SENTINEL_LOGS_PATH` ortam değişkenini ayarla. Gerekli sütunlar örnek CSV'de görülebilir. Model performansı yukarıda deney sonuçları olarak raporlanır. Panel metrikleri açık olan kayıtları sayar.

### FastAPI ve PostgreSQL

`.env.example` dosyasını `.env` olarak kopyala ve `POSTGRES_PASSWORD` için kendine ait bir değer gir.

```sh
docker compose up --build --wait
curl --fail http://localhost:8000/stats
```

İsteğe bağlı olarak `.env` içinde `SENTINEL_API_KEY` ayarla. Bu durumda `/stats` ve `/alarms` isteklerine `X-API-Key` başlığı ekle. Anahtar boşken API yerel geliştirme için bu iki ucu kimlik doğrulamasız sunar. Sağlık ucu anahtar gerektirmez.

Mevcut kurulumlarda şemayı yeniden uygulamak için `docker compose run --rm init-db` çalıştır. Geçiş mevcut kayıtları korur ve ilk çalıştırmada kimlik ile indeksleri ekler.

Compose, API başlamadan önce `security_logs` tablosunu oluşturur. Başlangıçta API'deki `/stats` ve `/alarms` boş liste döndürür. Paneldeki örnek CSV, API veritabanından bağımsızdır. API'yi doğrudan çalıştırmak için erişilebilir bir PostgreSQL veritabanı, hazırlanmış tablo ve `DATABASE_URL` veya PostgreSQL ortam ayarları gerekir.

Mevcut PostgreSQL biriminde parola ilk kurulumdan kalır. Yeni bir parolaya geçiyorsan mevcut veritabanında kullanıcı parolasını da değiştir.

[Notebook'lar](notebooks/) tarihi Colab deneylerini içerir. Yerel servisler için bu sayfadaki komutları kullan.
