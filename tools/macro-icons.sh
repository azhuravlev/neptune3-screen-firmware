#!/bin/sh
# Иконки избранных макросов: Material Symbols Rounded (@material-symbols/svg-400
# 0.51.0) 40×40 с -density 480, цвет #E6E9EE на фоне плитки главной #282E38 —
# так же, как растеризованы остальные иконки n3s. Номера картинок с 268 по порядку списка;
# тот же порядок — у MACRO_ICONS в сервисе (config.py), имя иконки в конфиге
# сервиса указано в комментарии справа.
#
# Запуск: firmware/tools/macro-icons.sh <каталог rounded из пакета svg-400>
set -eu

svg=$1
out=$(dirname "$0")/../src/images
n=268
for name in \
    download `# load` \
    upload `# unload` \
    local_parking `# park` \
    cleaning_services `# clean` \
    water_drop `# purge` \
    home `# home` \
    grid_on `# level` \
    lightbulb `# light` \
    mode_fan `# fan` \
    local_fire_department `# heat` \
    ac_unit `# cool` \
    conversion_path `# filament` \
    colorize `# nozzle` \
    play_arrow `# play` \
    stop `# stop` \
    star `# star`; do
    magick -background none -density 480 "$svg/$name.svg" -resize 40x40 \
        -fill "#E6E9EE" -colorize 100 \
        -background "#282E38" -alpha remove -alpha off "$out/$n.png"
    n=$((n + 1))
done
echo "иконки 268..$((n - 1)) в $out"

# 284 — заставка (tools/render_logo.py); 285 — красная report для E-stop на
# фоне страницы: цвет опасности стиля #DC3545
magick -background none -density 480 "$svg/report.svg" -resize 40x40 \
    -fill "#DC3545" -colorize 100 \
    -background "#14171C" -alpha remove -alpha off "$out/285.png"
echo "иконка 285 в $out"
