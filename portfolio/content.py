"""Starter content loaded by `manage.py setup_site`. Everything here can be edited in the admin afterwards."""

CATEGORIES = ["Yaşayış", "Kommersiya", "Sənaye", "İşıqlandırma"]

SERVICES = [
    {
        "title": "Elektrik montajı",
        "description": "Yeni tikili və təmirdə tam daxili elektrik xətlərinin çəkilməsi.",
        "body": """Elektrik montajı evin, mənzilin və ya obyektin bütün elektrik sisteminin sıfırdan qurulmasıdır: girişdən paylayıcı panelə, paneldən isə hər rozetka, açar və işıq nöqtəsinə qədər.

## İş necə aparılır
- Obyektə baxış və cihazların gücünə görə yükün hesablanması
- Rozetka, açar və işıq nöqtələrinin yerlərinin sizinlə birlikdə müəyyən edilməsi
- Xətlərin qruplara bölünməsi: işıqlandırma, rozetkalar, kondisioner və mətbəx texnikası ayrı-ayrı
- Kabellərin yükə uyğun en kəsiyi ilə çəkilməsi
- Paylayıcı panelin yığılması və hər xəttin ayrıca avtomatla qorunması
- Sistemin yoxlanılması və təhvil

## Nə vaxt lazımdır
Yeni tikili mənzilin təmiri, fərdi evin tikintisi, ofis və ya mağazanın açılışı zamanı. Elektrik montajı suvaq işlərindən əvvəl aparılır, ona görə ustaya təmirin əvvəlində müraciət etmək daha düzgündür.

## Niyə keyfiyyətli montaj vacibdir
Düzgün seçilməyən kabel və avtomat xətlərin qızmasına, avtomatın tez-tez atmasına və yanğın riskinə səbəb olur. Keyfiyyətli elektrik montajı illərlə problemsiz işləyən sistem deməkdir.""",
    },
    {
        "title": "Paylayıcı panellər",
        "description": "Avtomatlar, UZO və sayğac lövhələrinin yığılması və quraşdırılması.",
        "body": """Paylayıcı panel (elektrik şiti) evin elektrik sisteminin mərkəzidir. Bütün xətlər buradan başlayır və hər biri öz avtomatı ilə qorunur.

## Paneldə nə olur
- Giriş avtomatı
- Hər xətt üçün ayrıca avtomat açarlar
- UZO və ya diferensial avtomat — cərəyan sızmasından qoruyur
- Gərginlik relesi — texnikanı gərginlik sıçrayışından qoruyur
- Sıfır və torpaqlama şinləri

## Hansı işlər görülür
- Yeni panelin yığılması və quraşdırılması
- Köhnə panelin yenisi ilə əvəz olunması
- Mövcud panelə yeni xəttin və avtomatın əlavə edilməsi
- Xətlərin nişanlanması — hansı avtomatın hansı otağa aid olduğu aydın olur

Səliqə ilə yığılmış panel nasazlığı tapmağı asanlaşdırır və sonradan yeni xətt əlavə etməyə imkan verir.""",
    },
    {
        "title": "İşıqlandırma",
        "description": "Daxili və xarici işıqlandırma, LED və dekorativ həllər.",
        "body": """İşıqlandırma həm rahatlıq, həm də interyerin görünüşü üçün vacibdir. Düzgün planlanmış işıq otağı daha geniş, iş yerini isə daha rahat göstərir.

## Görülən işlər
- Lüstr, çilçıraq və divar lampalarının quraşdırılması
- Asma tavanda spot işıqların yerləşdirilməsi
- LED lentlərin və gizli işıqlandırmanın montajı
- Həyət, fasad və giriş işıqlandırması
- Hərəkət sensorlu işıqların qoşulması
- Keçid açarları və dimmerlərin quraşdırılması

## Obyektlər üçün
Mağaza, ofis, kafe və anbarlarda işıqlandırma sahənin təyinatına görə seçilir və ayrıca xətlərlə idarə olunur.""",
    },
    {
        "title": "Rozetka və açarların quraşdırılması",
        "description": "Yeni rozetka və açar nöqtələrinin çəkilməsi, köhnələrinin dəyişdirilməsi.",
        "body": """Rozetka və açarlar gündəlik ən çox istifadə olunan elektrik nöqtələridir. Boşalmış, qızan və ya qığılcım verən rozetka təhlükəlidir və dəyişdirilməlidir.

## Görülən işlər
- Yeni rozetka və açar nöqtələrinin çəkilməsi
- Köhnə rozetka və açarların dəyişdirilməsi
- Mətbəx texnikası, kondisioner və su qızdırıcısı üçün ayrıca güc xətləri
- İnternet və televiziya rozetkalarının quraşdırılması
- Torpaqlamalı rozetkaların qoşulması

## Nəyə diqqət edilir
Güclü cihazlar üçün rozetka ayrıca xətt və uyğun avtomatla qoşulur. Hamam və mətbəx kimi nəm yerlərdə xətlər UZO ilə qorunur.""",
    },
    {
        "title": "Nasazlıqların aradan qaldırılması",
        "description": "Qısaqapanma, yanma və gərginlik problemlərinin tez tapılması.",
        "body": """İşıq sönüb, avtomat atır, rozetka işləmir və ya yanıq iyi gəlir — bunlar elektrik nasazlığının əlamətləridir. Səbəb tapılmadan avtomatı təkrar qoşmaq təhlükəlidir.

## Ən çox rast gəlinən nasazlıqlar
- Avtomatın tez-tez atması
- Qısaqapanma
- Rozetka və açarların qızması, qığılcım verməsi
- Evin bir hissəsində işığın olmaması
- İşıqların yanıb-sönməsi
- Gərginliyin düşməsi və ya sıçraması

## İş necə aparılır
Əvvəlcə nasazlığın yeri və səbəbi ölçü cihazları ilə müəyyən edilir, sonra zədələnmiş hissə təmir olunur və ya dəyişdirilir. Təmirdən sonra xətt yoxlanılır.

Yanıq iyi və ya tüstü hiss etdikdə dərhal giriş avtomatını söndürün və ustaya zəng edin.""",
    },
    {
        "title": "Torpaqlama və mühafizə",
        "description": "Torpaqlama konturu və ildırımdan mühafizə sistemləri.",
        "body": """Torpaqlama cihazın gövdəsinə düşən təhlükəli gərginliyi torpağa ötürür və insanı elektrik vurmasından qoruyur. Paltaryuyan, su qızdırıcısı və soyuducu kimi cihazlar üçün xüsusilə vacibdir.

## Görülən işlər
- Fərdi evlər üçün torpaqlama konturunun qurulması
- Paneldə torpaqlama şininin quraşdırılması və xətlərin qoşulması
- UZO və diferensial avtomatların quraşdırılması
- Gərginlik relesi ilə texnikanın qorunması
- İldırımdan mühafizə sistemləri

## Nə vaxt lazımdır
Cihazın gövdəsinə toxunanda cərəyan hiss olunursa, bu, torpaqlamanın olmadığını və ya düzgün işləmədiyini göstərir.""",
    },
    {
        "title": "Smart ev və zəif cərəyan",
        "description": "Ağıllı açarlar, kamera, internet və domofon xətləri.",
        "body": """Zəif cərəyan sistemləri evin və obyektin rabitə və təhlükəsizlik hissəsidir. Smart ev həlləri isə işığı və cihazları telefondan idarə etməyə imkan verir.

## Görülən işlər
- Ağıllı açar və rozetkaların quraşdırılması
- İşıqlandırmanın telefondan idarə olunması
- Müşahidə kameraları üçün xətlərin çəkilməsi
- İnternet və televiziya kabellərinin çəkilməsi
- Domofon və zəng sistemləri

Bu xətləri təmir zamanı, güc xətləri ilə birlikdə planlamaq daha rahatdır — sonradan divarı yenidən açmaq lazım gəlmir.""",
    },
    {
        "title": "Köhnə naqillərin dəyişdirilməsi",
        "description": "Köhnə və alüminium naqillərin müasir mis kabellərlə əvəz olunması.",
        "body": """Köhnə binalarda elektrik xətləri bugünkü məişət texnikasının yükü üçün nəzərdə tutulmayıb. Kondisioner, su qızdırıcısı və mətbəx texnikası eyni vaxtda işləyəndə köhnə naqillər qızır.

## Dəyişməyin vaxtı çatdığını göstərən əlamətlər
- Avtomat və ya qoruyucu tez-tez atır
- Rozetkalar qızır, rəngi dəyişir
- Güclü cihaz qoşulanda işıq zəifləyir
- Naqillərin izolyasiyası bərkiyib və çatlayır
- Evdə alüminium naqillər var

## Görülən işlər
- Mövcud xətlərin vəziyyətinin yoxlanılması
- Naqillərin tam və ya hissə-hissə mis kabellə əvəz olunması
- Xətlərin qruplara bölünməsi və yeni panelin yığılması
- Torpaqlamalı rozetkalara keçid""",
    },
]

AREAS = [
    {
        "name": "Bakı",
        "locative": "Bakıda",
        "districts": "Yasamal, Nəsimi, Nərimanov, Səbail, Xətai, Nizami, Binəqədi, Sabunçu, Suraxanı, Xəzər, Qaradağ, Pirallahı",
        "intro": "Bakıda elektrik ustası axtarırsınız? Əziz Qiyaslı paytaxtın bütün rayonlarında mənzil, ev, ofis və obyektlər üçün keyfiyyətli elektrik işləri görür.",
        "body": """## Bakıda hansı elektrik işləri görülür
Bakıda ən çox müraciət olunan işlər yeni tikili mənzillərin təmirində elektrik montajı, köhnə binalarda naqillərin dəyişdirilməsi, paylayıcı panellərin yığılması və ofis, mağaza kimi obyektlərin elektrik təchizatıdır.

- Yeni tikili mənzillərdə sıfırdan elektrik montajı
- Köhnə binalarda naqillərin və panelin yenilənməsi
- Fərdi evlər və bağ evləri üçün panel və torpaqlama
- Ofis, mağaza, restoran və anbarların elektrik işləri
- Nasazlıqların tapılması və təmiri

## Bakıda usta çağırmaq
Usta çağırmaq üçün zəng etmək və ya yazmaq kifayətdir. Ünvanı, işin təxmini həcmini və mümkünsə fotoları göndərin — bu, işi əvvəlcədən qiymətləndirməyə kömək edir.

## Keyfiyyətli elektrik işi nə deməkdir
Kabel və avtomatlar yükə uyğun seçilir, xətlər qruplara bölünür, birləşmələr etibarlı aparılır və iş bitəndə sistem yoxlanılır. Bakıda keyfiyyətli usta axtaranlar üçün əsas fərq məhz bu detallardadır.""",
        "faqs": [
            ("Bakının hansı rayonlarına usta gəlir?", "Bakının bütün rayonlarına: Yasamal, Nəsimi, Nərimanov, Səbail, Xətai, Nizami, Binəqədi, Sabunçu, Suraxanı, Xəzər, Qaradağ və Pirallahı."),
            ("Bakıda elektrik ustasının qiyməti nə qədərdir?", "Qiymət işin növündən və həcmindən asılıdır. Ünvanı və işin təsvirini göndərin, sizə təxmini qiymət deyiləcək."),
        ],
    },
    {
        "name": "Sumqayıt",
        "locative": "Sumqayıtda",
        "districts": "Mikrorayonlar, Məhəllələr, Corat, H.Z.Tağıyev qəsəbəsi",
        "intro": "Sumqayıtda elektrik ustası lazımdır? Əziz Qiyaslı Sumqayıtın mikrorayon və məhəllələrində mənzil, ev və obyektlər üçün elektrik montajı, panel və təmir işləri görür.",
        "body": """## Sumqayıtda elektrik ustası xidmətləri
Sumqayıtda köhnə tikili yaşayış binaları çoxdur, buna görə ən çox tələb olunan işlər köhnə naqillərin dəyişdirilməsi, panelin yenilənməsi və nasazlıqların aradan qaldırılmasıdır. Yeni tikili mənzillər və fərdi evlər üçün isə sıfırdan elektrik montajı aparılır.

- Mənzil təmirində elektrik xətlərinin çəkilməsi
- Köhnə alüminium naqillərin mis kabellə əvəz olunması
- Paylayıcı panelin yığılması, avtomat və UZO quraşdırılması
- Kondisioner və su qızdırıcısı üçün ayrıca xətlər
- Mağaza və obyektlərin elektrik işləri

## Sumqayıta çağırış
Sumqayıtın mikrorayonları, məhəllələri və ətraf qəsəbələri üzrə müraciət qəbul olunur. Zəng edin və ya yazın, ünvanı və işin həcmini bildirin.

## Obyektlər üçün
Sumqayıtda emalatxana, sex və anbar kimi obyektlər üçün güc xətlərinin çəkilməsi və paylayıcı lövhələrin yığılması da görülən işlərdəndir.""",
        "faqs": [
            ("Sumqayıtda elektrik ustası evə gəlirmi?", "Bəli. Sumqayıtın mikrorayon və məhəllələrinə, həmçinin ətraf qəsəbələrə çağırış qəbul olunur."),
            ("Sumqayıtda köhnə mənzildə naqilləri dəyişmək olarmı?", "Bəli. Xətlər yoxlanılır, ehtiyac olan hissə və ya bütün naqillər mis kabellə əvəz olunur və panel yenilənir."),
        ],
    },
    {
        "name": "Lökbatan",
        "locative": "Lökbatanda",
        "districts": "Lökbatan, Puta, Sahil, Qızıldaş, Müşfiqabad, Səngəçal",
        "intro": "Lökbatanda elektrik ustası axtarırsınız? Əziz Qiyaslı Lökbatan qəsəbəsində və Qaradağ rayonunun yaxın ərazilərində evlər və obyektlər üçün elektrik işləri görür.",
        "body": """## Lökbatanda elektrik işləri
Lökbatanda fərdi yaşayış evləri çoxdur, ona görə burada ən çox görülən işlər evin tam elektrik montajı, torpaqlama konturunun qurulması, həyət işıqlandırması və paylayıcı panelin yığılmasıdır.

- Fərdi evlərdə sıfırdan elektrik montajı
- Torpaqlama və gərginlik relesi ilə texnikanın qorunması
- Həyət, darvaza və fasad işıqlandırması
- Köhnə xətlərin və panelin yenilənməsi
- Nasazlıqların tapılması və təmiri

## Lökbatana usta çağırmaq
Lökbatan və ətraf qəsəbələr üzrə çağırış üçün zəng edin və ya yazın. İşin ünvanını və nə lazım olduğunu qısa yazmaq kifayətdir.

## Fərdi evlər üçün vacib məqamlar
Fərdi evdə giriş xəttinin gücü, torpaqlama və gərginlik sıçrayışından qoruma əvvəlcədən planlanmalıdır. Həyətdəki nasos, darvaza və işıqlar üçün ayrıca, UZO ilə qorunan xətlər çəkilir.""",
        "faqs": [
            ("Lökbatana elektrik ustası gəlirmi?", "Bəli. Lökbatan qəsəbəsi və Qaradağ rayonunun yaxın əraziləri üzrə çağırış qəbul olunur."),
            ("Lökbatanda fərdi evin elektrik işləri görülürmü?", "Bəli. Evin tam elektrik montajı, panel, torpaqlama və həyət işıqlandırması görülür."),
        ],
    },
]

FAQS = [
    ("Elektrik ustası hansı işləri görür?", "Elektrik ustası elektrik xətlərinin çəkilməsi, paylayıcı panelin yığılması, rozetka və açarların quraşdırılması, işıqlandırma, torpaqlama və elektrik nasazlıqlarının təmiri kimi işləri görür. Bəziləri bu peşəni “elektrik” və ya “elektrok ustası” da adlandırır — söhbət eyni ustadan gedir."),
    ("Elektrik ustasını necə çağırmaq olar?", "Saytdakı əlaqə səhifəsindən zəng edə, yaza və ya formanı doldura bilərsiniz. Ünvanı, işin həcmini və mümkünsə fotoları göndərin."),
    ("Hansı ərazilərə xidmət göstərilir?", "Əsas ərazilər Bakı, Sumqayıt və Lökbatandır. Layihədən asılı olaraq Azərbaycanın digər şəhər və rayonlarındakı obyektlər üçün də müraciət edə bilərsiniz."),
    ("Elektrik işlərinin qiyməti necə müəyyən olunur?", "Qiymət işin növündən, həcmindən və obyektin vəziyyətindən asılıdır. Dəqiq qiymət obyektə baxışdan və ya göndərdiyiniz foto və məlumatdan sonra deyilir."),
    ("Təmir zamanı elektrik işlərinə nə vaxt başlamaq lazımdır?", "Elektrik xətləri suvaqdan əvvəl çəkilir. Ona görə ustaya təmirin əvvəlində, mebel və texnikanın yerləri müəyyən olunanda müraciət etmək lazımdır."),
    ("Avtomat niyə tez-tez atır?", "Ən çox rast gəlinən səbəblər xəttin həddən artıq yüklənməsi, qısaqapanma, nasaz cihaz və ya köhnəlmiş avtomatdır. Səbəb tapılmadan avtomatı dəfələrlə qoşmaq təhlükəlidir."),
    ("Keyfiyyətli elektrik işini necə tanımaq olar?", "Xətlər qruplara bölünür, hər xəttin öz avtomatı olur, kabel yükə uyğun seçilir, panel səliqəli və nişanlanmış olur, nəm yerlər UZO ilə qorunur və iş bitəndə sistem yoxlanılır."),
    ("Köhnə evdə naqilləri dəyişmək lazımdırmı?", "Rozetkalar qızırsa, avtomat tez-tez atırsa və ya evdə alüminium naqillər varsa, xətlərin yoxlanılması və ehtiyac olduqda dəyişdirilməsi məsləhətdir."),
]

ARTICLES = [
    {
        "title": "Avtomat niyə tez-tez atır? 5 əsas səbəb",
        "summary": "Avtomat açarın atması nasazlığın özü deyil, xəbərdarlıqdır. Ən çox rast gəlinən beş səbəb və nə etmək lazım olduğu.",
        "body": """Avtomat açar xətti və evi qoruyur: təhlükə yarananda cərəyanı kəsir. Yəni avtomatın atması problemin özü deyil, problemin əlamətidir.

## 1. Xətt həddən artıq yüklənib
Eyni xəttə eyni vaxtda bir neçə güclü cihaz qoşulanda — məsələn, çaydan, soba və paltaryuyan — cərəyan avtomatın həddini keçir. Cihazlardan birini söndürəndə problem itirsə, səbəb yüklənmədir. Həll yolu güclü cihazlar üçün ayrıca xətt çəkməkdir.

## 2. Qısaqapanma
Naqillərin izolyasiyası zədələnəndə faza ilə sıfır bir-birinə toxunur və avtomat dərhal atır. Bu halda avtomatı təkrar-təkrar qoşmaq olmaz.

## 3. Nasaz cihaz
Avtomat yalnız müəyyən bir cihaz qoşulanda atırsa, səbəb çox vaxt cihazın özündədir. Cihazı başqa rozetkada yoxlayın: yenə atırsa, cihaz təmir olunmalıdır.

## 4. Boşalmış birləşmələr
Paneldə və ya rozetkada boşalmış kontakt qızır, bu da avtomatın atmasına və hətta plastikin əriməsinə səbəb olur. Yanıq iyi bunun əsas əlamətidir.

## 5. Avtomat köhnəlib və ya düzgün seçilməyib
Uzun illər işləmiş avtomat zəifləyir. Bəzən isə avtomatın nominalı xəttin yükünə uyğun gəlmir.

## Nə etmək lazımdır
Daha böyük avtomat qoymaq həll deyil — bu, kabelin qızmasına və yanğına gətirib çıxara bilər. Səbəbi tapmaq üçün elektrik ustası çağırın: xətt ölçülür, nasaz hissə tapılır və aradan qaldırılır.""",
    },
    {
        "title": "Təmir zamanı elektrik işlərini necə planlamaq lazımdır",
        "summary": "Təmirə başlamazdan əvvəl elektrik üçün nələri düşünmək lazımdır: nöqtələr, xətlər və panel.",
        "body": """Elektrik təmirin ən əvvəlində planlanır, çünki xətlər divarın içində qalır və sonradan dəyişmək çətin və bahalı olur.

## Əvvəlcə mebel və texnikanın yerini müəyyən edin
Rozetka və açarların yeri mebelin, televizorun, mətbəx texnikasının və çarpayının yerindən asılıdır. Plan hazır olanda nöqtələri dəqiq qoymaq mümkündür.

## Rozetkaları kifayət qədər planlayın
Uzadıcılardan istifadə etməmək üçün hər otaqda kifayət qədər rozetka olmalıdır. Mətbəxdə iş masasının üstündə, yataq otağında çarpayının hər iki tərəfində, yazı masasının yanında rozetkalar nəzərdə tutun.

## Güclü cihazlar üçün ayrıca xətlər
Kondisioner, su qızdırıcısı, soba, paltaryuyan və qabyuyan üçün paneldən ayrıca xətt və avtomat çəkilir.

## Xətləri qruplara bölün
İşıqlandırma və rozetkalar ayrı xətlərdə olmalıdır. Belə olduqda bir xətdə nasazlıq yarananda evin qalan hissəsi işləməyə davam edir.

## Mühafizəni unutmayın
Hamam və mətbəx kimi nəm yerlər üçün UZO, texnikanı qorumaq üçün gərginlik relesi və torpaqlama nəzərdə tutulmalıdır.

## Zəif cərəyan xətləri
İnternet, televiziya, kamera və domofon kabelləri də eyni mərhələdə çəkilir.

Planı elektrik ustası ilə birlikdə hazırlamaq ən rahat yoldur: usta yükü hesablayır və xətləri düzgün bölür.""",
    },
    {
        "title": "UZO nədir və evdə niyə vacibdir",
        "summary": "UZO insanı elektrik vurmasından qoruyan cihazdır. Necə işləyir və harada quraşdırılmalıdır.",
        "body": """UZO (qoruyucu söndürmə qurğusu) cərəyan sızması olanda xətti saniyənin kiçik bir hissəsində söndürən cihazdır. Əsas vəzifəsi insanı elektrik vurmasından, evi isə yanğından qorumaqdır.

## UZO necə işləyir
Cihaz fazadan gedən və sıfırdan qayıdan cərəyanı müqayisə edir. Fərq yaranırsa, deməli cərəyanın bir hissəsi başqa yolla — məsələn, cihazın gövdəsindən və ya insan bədənindən — axır. UZO bunu hiss edib xətti söndürür.

## UZO avtomatdan nə ilə fərqlənir
Avtomat xətti həddən artıq yüklənmədən və qısaqapanmadan qoruyur, UZO isə cərəyan sızmasından. Onlar bir-birini əvəz etmir, birlikdə işləyir. Diferensial avtomat isə hər iki funksiyanı bir cihazda birləşdirir.

## Harada quraşdırılmalıdır
- Hamam və sanitar qovşaq xətləri
- Paltaryuyan, qabyuyan və su qızdırıcısı
- Mətbəx rozetkaları
- Həyət və çöl rozetkaları

## UZO tez-tez söndürürsə
Bu, xətdə və ya cihazda sızma olduğunu göstərir. UZO-nu sökmək və ya xətti ondan yan keçirmək olmaz — səbəbi tapmaq üçün ustaya müraciət edin.

## Yoxlama düyməsi
UZO-nun üzərində “T” (test) düyməsi var. Onu vaxtaşırı basın: cihaz sönürsə, işləyir.""",
    },
]
