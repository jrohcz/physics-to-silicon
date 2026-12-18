# 28F · co udělala chyba při učení

Dodatečná analýza 18. prosince. Píšu ji během druhého rozhovoru po přečtení prvního. Původní hodnocení, počet pokusů, losování, podmínky úspěchu a překlad do deště zůstávají beze změny. Tato poznámka se týká rozboru nad záznamy. Nezasahujeme do běžících měření ani do výukových otázek.

První vítězná dvojice `00 15 10 a2 48 90 08 05` dala při dokonalém přenosu jen 31 z 32 vyžadovaných odpovědí. Při čtení přijatých otázek se s požadovaným pravidlem v testu rozešla čtyřikrát. Pokaždé na čtvrté jedničce v řadě. Vzpomínka na úplně první otázku se při pokračování samými jedničkami nevytratila. Při prvním přehrání učení na Mini navíc stačilo opravit jeden vstupní bit s indexem 39. Vítězná dvojice se změnila na přesnou. Tyto výsledky jsou známé před zápisem dodatku.

Pro všechny hlavní rozhovory půjde o tři dodatečné kontroly.

1. Porovnat skutečně vyslané otázky a příklady s místně zachycenými. Nad původním slovníkem 32E znovu spočítat výběr na přijatých datech, při dosazení vyslaných otázek do výuky, při samostatném dosazení vyslaných odpovědí učitele a při obojím. Žádné změny zkušební řady. Pokud se při učení lišil jediný vstup, je to izolovaná změna jednoho bitu. Ve zbývajících případech uvést všechny dotčené pozice. Ověřit i druhou cestou podle C programu Lenova. Zde měníme odečty po měření. Není zaručeno, že by další fyzický pokus stejný výsledek zopakoval.
2. Z pouhých osmi bajtů a fyziky bez znalosti správného pravidla odvodit, kolik posledních otázek pro přesnou předpověď dnešní odpovědi stačí včetně dnešní otázky. Začínat na výchozí vodě BB. Projít všechny dosažitelné hladiny a porovnat všechny dvojice při shodném pokračování. U případů bez konečné délky hledat dvě stejně dlouhé historie začínající 0 a 1 a společné opakování, při němž se vrátí obě úplné hladiny a je možné přečíst rozdíl. Oddělit délku použitelné historie od velikosti paměti. Dva střídající se stavy nepotřebují rostoucí kapacitu.
3. Na skutečných závěrečných 96 otázkách u všech běhů oddělit nesouhlas s ideálním pravidlem na místním vstupu, změnu očekávané odpovědi v důsledku předchozího přenosu otázek a rozdíl mezi odpovědí vody a výsledkem zpětného přenosu. Tyto rozdíly se mohou překrývat i vyrušit. Ukázat, které části nalezeného cyklu skutečně proběhly na Lenovu, a co vyplývá až z opakování na Mini.

Dodatek má vysvětlit nečekanou chybu. Při plánovaném přenosu 32H nesmí dodatečně lepší dvojice nahradit tu, kterou skutečně vybralo Lenovo.
