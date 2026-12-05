# Фотографии Helsinki Deblur Challenge

Двадцать фрагментов вырезаны из `HDC2021_example_text_images.jpg` для десяти нечётных уровней от 1 до 19. Подписи и зазоры между кадрами убраны. Фрагменты сохранены в PNG без масштабирования. Снимки с фокусом получили метку `sharp`, соответствующие снимки камеры с расфокусировкой — `blurred`.

Источник — Markus Juvonen, Samuli Siltanen, Fernando Silva de Moura. *Helsinki Deblur Challenge 2021 test dataset*, версия 1.0, Zenodo, 2021. [Запись набора](https://doi.org/10.5281/zenodo.5713637), [лицензия CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Кадры показывают текст на электронном дисплее в лабораторной установке. Разметка отражает настройки эксперимента авторов. [Описание съёмки](https://fips.fi/data-challenges/helsinki-deblur-challenge-2021/).

В [labels.csv](labels.csv) указаны четыре пары уровней 1, 3, 7 и 13 для первоначальной проверки порога с синтетических страниц. В [calibrated_labels.csv](calibrated_labels.csv) те же четыре пары используются для подбора порога, а шесть остальных — для проверки.
