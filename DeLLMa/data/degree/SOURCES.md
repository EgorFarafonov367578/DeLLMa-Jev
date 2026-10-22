# Test domain `degree`: where the numbers come from

Found by web search on 2026-10-23; the primary reports were not opened.

- Journalist, 59,200 RUB / month: median salary offered on hh.ru for 2025 (TASS, via
  https://finance.mail.ru/article/v-hhru-rasskazali-o-srednej-predlagaemoj-zarplate-zhurnalistam-v-rf-69197211/).
- Programmer, 180,000 RUB / month: median IT salary by Habr Career (all IT roles, not only
  developers; the period is not stated exactly), via https://quick-offer.ru/news/programmers-salary
  and https://kedu.ru/press-center/articles/info-prog-skolko-zarabatyvaet-programmist-zarplaty-po-opytu-yazykam-i-regionam/.
- Russia, median 73,871 RUB (Rosstat, April 2025): https://brobank.ru/srednyaya-zarplata-v-rossii/.
- IT vs national average (hh.ru, May 2026): https://www.comnews.ru/content/245094/2026-05-04/2026-w19/1009/hhru-sfere-it-predlagayut-zarplatu-17-bolshe-chem-srednem-rf.

Ground truth (`ground-truth.csv`): utility = median salary x calm-stability weight. The weights
(journalist 0.4, programmer 0.7) are an assumption, not data: they stand for "stable and calm" in the
goal. The outcome of a 2026 choice is not observable yet, so the 2025 salaries stand in for it.
