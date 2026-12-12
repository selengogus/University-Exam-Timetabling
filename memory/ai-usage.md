# AI usage record

**Human contributors only.** Team members must write and update their own entries. AI assistants must leave this record unchanged. Add one row per distinct use and describe what you personally verified or corrected. Use the completed record to prepare the disclosure required by `INF444_Projet.pdf`, p. 2, §5.

| Team member | AI tool | Task | Contribution used in the project | What I verified or corrected |
|---|---|---|---|---|


Mali: Conflict matrix'in oluşturan fonksiyonun testlerin yazımında yardım aldım. Benchmark oluşturma kısmında özellikle formatting ve verilerin rapora aktarılması kısmında destek aldım. Relaxed problemi oluşturduktan sonra kontrol amaçlı danıştım. Raporu yazarken çeviri amaçlı kullandım. Kendi değerlendirme fonksiyonumu yazdıktan sonra alternatif fonksiyonları öğrenmek amacıyla danıştım. Greedy algoritmasının testlerinin yazımında yardım aldım. Rapordaki referansların düzenlenmesinde kullandım.

Selen: src kod implemantasyonu sonrası kontrol amaçlı danıştım. test verilerinin çeşitliliği için yardım aldım. rapor ve sunumda .tex dosyalarının modifikasyonu için yardım aldım.

Sanberk: Simulated Annealing algoritmasinin kodu gelistirme ve sistem entgrasyonu sirasinda, yazilan sistemin analizi ve gerekli eklerin yapilmasinda, eksik test senaryolarinin belirlenmesinde, hata ayiklama sureclerinde yardim aldim. Ek olarak proje rapor ve sunumunda fransizca dil bilgisi ve gramer hatalarinin kontrolu, bunlarin latexde rapor haline getirilmesi icin kullandim.

Kylian : J'ai utilisé ChatGPT pour convertir mon texte de structure ( design site , algorithmes , choix des algorithmes ) en prompt . J'ai ensuite demandé à Claude d'écrire le code présent dans le dossier "demo/" .  Le serveur, la page, les tests et le README sont aussi de l'IA . 

J'ai repéré que le glouton manquait et demandé son ajout, j'ai demandé le panneau "Inscriptions" et ré ajusté le design .

J'ai ensuite vérifié à la main la pénalité de l'exemple à 4 examens et celle de mon propre planning puis comparé avec la démo .

J'ai cassé la formule du coût ( 2.0 ** -gap en 2.0 ** gap ) pour vérifier que un test échoue ( 49,0 au lieu de 35,5 avec messages d'erreurs ) puis j'ai restauré le fichier. 

Comparaison avec mon code et celui du groupe pour les algorithmes suivants : recuit simulé , glouton , backtracking .

Modification des compteurs par créneau demandé à Claude puis saisie et testée par moi ( commit 165f1b3 ).
