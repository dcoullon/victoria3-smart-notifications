"""Smart Treaties: every player-facing string, in the 11 languages Victoria 3
ships. tools/gen_smart_trade_gui.py expands the @@TOKENS@@ and writes one
localization file per language, so the eleven cannot drift apart.

Game terms come from vanilla's own localization (2026-10-06, game 1.13.11),
as Build All's did, so the mod reads like the panel around it:
  shipping lane    concept_shipping_lane     merchant marine  merchant_marine
  treasury         concept_treasury          market           concept_market
  money transfer   money_transfer            port             building_port
  acceptance       TREATY_ARTICLE_DRAFT_ACCEPTANCE_TOOLTIP (the treaty sense;
                   concept_acceptance is the CULTURAL one, e.g. Russian
                   "Терпимость", and would be wrong here)
Register follows Build All: French "vous", German "Sie", Spanish "tú".

Rules for editing:
- Keep every [...] and @@TOKEN@@ exactly as in English
  (check_translations_match_english compares the calls per key).
- No literal square brackets as decoration, no double quotes.
- "(ST)" stays as is in every language: it names the mod.
- Button labels (ST_BTN_*) must fit the 58px button; keep them to 7 Latin
  characters or 3 CJK characters (check_st_button_labels_fit).
"""

LANGS = ["english", "french", "german", "spanish", "braz_por", "polish",
         "russian", "simp_chinese", "japanese", "korean", "turkish"]

# {TQ} is replaced per key (signed article vs draft); everything else is a token.
S = {}

S["ST_A_HEADER"] = {
    "english": "#header [Article.GetGoods.GetName], [Article.GetQuantity|0] a week to [Article.GetTargetCountry.GetNameNoFormatting]#!",
    "french": "#header [Article.GetGoods.GetName], [Article.GetQuantity|0] par semaine vers [Article.GetTargetCountry.GetNameNoFormatting]#!",
    "german": "#header [Article.GetGoods.GetName], [Article.GetQuantity|0] pro Woche an [Article.GetTargetCountry.GetNameNoFormatting]#!",
    "spanish": "#header [Article.GetGoods.GetName], [Article.GetQuantity|0] por semana a [Article.GetTargetCountry.GetNameNoFormatting]#!",
    "braz_por": "#header [Article.GetGoods.GetName], [Article.GetQuantity|0] por semana para [Article.GetTargetCountry.GetNameNoFormatting]#!",
    "polish": "#header [Article.GetGoods.GetName], [Article.GetQuantity|0] na tydzień, odbiorca: [Article.GetTargetCountry.GetNameNoFormatting]#!",
    "russian": "#header [Article.GetGoods.GetName], [Article.GetQuantity|0] в неделю, получатель: [Article.GetTargetCountry.GetNameNoFormatting]#!",
    "simp_chinese": "#header [Article.GetGoods.GetName]，每周[Article.GetQuantity|0]，输往[Article.GetTargetCountry.GetNameNoFormatting]#!",
    "japanese": "#header [Article.GetGoods.GetName]、週[Article.GetQuantity|0]、[Article.GetTargetCountry.GetNameNoFormatting]へ#!",
    "korean": "#header [Article.GetGoods.GetName], 주당 [Article.GetQuantity|0], 수령국: [Article.GetTargetCountry.GetNameNoFormatting]#!",
    "turkish": "#header [Article.GetGoods.GetName], haftada [Article.GetQuantity|0], alıcı: [Article.GetTargetCountry.GetNameNoFormatting]#!",
}
S["ST_A_PAID_BY"] = {
    "english": "Paid for by [Article.GetSourceCountry.GetNameNoFormatting]. No cost to you.",
    "french": "Payé par [Article.GetSourceCountry.GetNameNoFormatting]. Gratuit pour vous.",
    "german": "Bezahlt von [Article.GetSourceCountry.GetNameNoFormatting]. Für Sie kostenlos.",
    "spanish": "Lo paga [Article.GetSourceCountry.GetNameNoFormatting]. Sin coste para ti.",
    "braz_por": "Pago por [Article.GetSourceCountry.GetNameNoFormatting]. Sem custo para você.",
    "polish": "Płaci: [Article.GetSourceCountry.GetNameNoFormatting]. Dla ciebie bez kosztów.",
    "russian": "Платит: [Article.GetSourceCountry.GetNameNoFormatting]. Для вас бесплатно.",
    "simp_chinese": "由[Article.GetSourceCountry.GetNameNoFormatting]支付，你无需花费。",
    "japanese": "[Article.GetSourceCountry.GetNameNoFormatting]が支払います。あなたの負担はありません。",
    "korean": "[Article.GetSourceCountry.GetNameNoFormatting]이(가) 지불합니다. 비용이 들지 않습니다.",
    "turkish": "[Article.GetSourceCountry.GetNameNoFormatting] öder. Size maliyeti yok.",
}
S["ST_A_SALE"] = {
    "english": "Sale: @money![@@A_SALE@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PP@@|2])",
    "french": "Vente : @money![@@A_SALE@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PP@@|2])",
    "german": "Verkauf: @money![@@A_SALE@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PP@@|2])",
    "spanish": "Venta: @money![@@A_SALE@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PP@@|2])",
    "braz_por": "Venda: @money![@@A_SALE@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PP@@|2])",
    "polish": "Sprzedaż: @money![@@A_SALE@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PP@@|2])",
    "russian": "Продажа: @money![@@A_SALE@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PP@@|2])",
    "simp_chinese": "出售：@money![@@A_SALE@@|D+=]（[Article.GetQuantity|0] x @money![@@A_PP@@|2]）",
    "japanese": "売却：@money![@@A_SALE@@|D+=]（[Article.GetQuantity|0] x @money![@@A_PP@@|2]）",
    "korean": "판매: @money![@@A_SALE@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PP@@|2])",
    "turkish": "Satış: @money![@@A_SALE@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PP@@|2])",
}
S["ST_A_PURCHASE"] = {
    "english": "Purchase: @money![@@NEG_A_BUY@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PH@@|2])",
    "french": "Achat : @money![@@NEG_A_BUY@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PH@@|2])",
    "german": "Einkauf: @money![@@NEG_A_BUY@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PH@@|2])",
    "spanish": "Compra: @money![@@NEG_A_BUY@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PH@@|2])",
    "braz_por": "Compra: @money![@@NEG_A_BUY@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PH@@|2])",
    "polish": "Zakup: @money![@@NEG_A_BUY@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PH@@|2])",
    "russian": "Закупка: @money![@@NEG_A_BUY@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PH@@|2])",
    "simp_chinese": "购买：@money![@@NEG_A_BUY@@|D+=]（[Article.GetQuantity|0] x @money![@@A_PH@@|2]）",
    "japanese": "購入：@money![@@NEG_A_BUY@@|D+=]（[Article.GetQuantity|0] x @money![@@A_PH@@|2]）",
    "korean": "구매: @money![@@NEG_A_BUY@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PH@@|2])",
    "turkish": "Alış: @money![@@NEG_A_BUY@@|D+=] ([Article.GetQuantity|0] x @money![@@A_PH@@|2])",
}
_LANE = "[Article.GetShippingLane.GetBeginState.GetName]"
_LANE2 = "[Article.GetShippingLane.GetEndState.GetName]"
S["ST_A_SHIP"] = {
    "english": f"Shipping: @money![@@NEG_A_SHIP@@|D+=] ({_LANE} to {_LANE2})",
    "french": f"Voie de navigation : @money![@@NEG_A_SHIP@@|D+=] (de {_LANE} à {_LANE2})",
    "german": f"Schifffahrtsweg: @money![@@NEG_A_SHIP@@|D+=] ({_LANE} nach {_LANE2})",
    "spanish": f"Ruta marítima: @money![@@NEG_A_SHIP@@|D+=] (de {_LANE} a {_LANE2})",
    "braz_por": f"Via de Embarcações: @money![@@NEG_A_SHIP@@|D+=] (de {_LANE} a {_LANE2})",
    "polish": f"Szlak żeglugowy: @money![@@NEG_A_SHIP@@|D+=] ({_LANE} → {_LANE2})",
    "russian": f"Маршрут поставок: @money![@@NEG_A_SHIP@@|D+=] ({_LANE} → {_LANE2})",
    "simp_chinese": f"船运线路：@money![@@NEG_A_SHIP@@|D+=]（{_LANE} → {_LANE2}）",
    "japanese": f"航路：@money![@@NEG_A_SHIP@@|D+=]（{_LANE} → {_LANE2}）",
    "korean": f"항로: @money![@@NEG_A_SHIP@@|D+=] ({_LANE} → {_LANE2})",
    "turkish": f"Nakliye Rotası: @money![@@NEG_A_SHIP@@|D+=] ({_LANE} → {_LANE2})",
}
S["ST_SHIP_NONE"] = {
    "english": "Shipping: none, the markets touch",
    "french": "Voie de navigation : aucune, les marchés se touchent",
    "german": "Schifffahrtsweg: keiner, die Märkte grenzen aneinander",
    "spanish": "Ruta marítima: ninguna, los mercados son vecinos",
    "braz_por": "Via de Embarcações: nenhuma, os mercados são vizinhos",
    "polish": "Szlak żeglugowy: brak, rynki graniczą ze sobą",
    "russian": "Маршрут поставок: не нужен, рынки граничат",
    "simp_chinese": "船运线路：无，两个市场相邻",
    "japanese": "航路：なし、市場が隣接しています",
    "korean": "항로: 없음, 시장이 맞닿아 있습니다",
    "turkish": "Nakliye Rotası: yok, pazarlar komşu",
}
_NET_WEEK_UNIT = {
    # (label, "a week" phrase with {X}, "a unit" phrase with {Y})
    "english": ("Net:", "{X} a week", "{Y} a unit"),
    "french": ("Net :", "{X} par semaine", "{Y} l'unité"),
    "german": ("Netto:", "{X} pro Woche", "{Y} pro Einheit"),
    "spanish": ("Neto:", "{X} por semana", "{Y} por unidad"),
    "braz_por": ("Saldo:", "{X} por semana", "{Y} por unidade"),
    "polish": ("Netto:", "{X} na tydzień", "{Y} za jednostkę"),
    "russian": ("Итог:", "{X} в неделю", "{Y} за единицу"),
    "simp_chinese": ("净额：", "每周{X}", "每单位{Y}"),
    "japanese": ("収支：", "週{X}", "1単位あたり{Y}"),
    "korean": ("수지:", "주당 {X}", "단위당 {Y}"),
    "turkish": ("Net:", "haftada {X}", "birim başına {Y}"),
}
for key, net, pu in (("ST_A_NET_LANE", "A_NET_LANE", "PU_LANE"), ("ST_A_NET_LAND", "A_NET_LAND", "PU_LAND")):
    S[key] = {}
    for lang, (label, week, unit) in _NET_WEEK_UNIT.items():
        sep = "" if lang in ("simp_chinese", "japanese") else " "
        x = f"@money![@@{net}@@|D+=]"
        y = f"@money![@@{pu}@@|2+=]"
        S[key][lang] = f"#bold {label}{sep}{week.format(X=x)}#! ({unit.format(Y=y)})"
# The net includes what the draft changes on units already sent (D_STACK, 0
# when none), so it reads as the joint gain the suggestions use (2026-12-02).
for key, x in (("ST_D_NET_LAND", "@money![@@D_NET_LAND@@|D+=]"), ("ST_D_NET_SEA", "~@money![@@D_NET_MID@@|D+=]")):
    S[key] = {}
    for lang, (label, week, unit) in _NET_WEEK_UNIT.items():
        sep = "" if lang in ("simp_chinese", "japanese") else " "
        S[key][lang] = f"#bold {label}{sep}{week.format(X=x)}#!"

S["ST_MM_NOTE"] = {   # {TQ} -> traded quantity, filled per key
    "english": "Shipping costs 1 merchant marine per [{TQ}|0] units, at @money![@@MMP@@|2] each in your market. More ports at home lower that price.",
    "french": "Le transport coûte 1 marine marchande toutes les [{TQ}|0] unités, à @money![@@MMP@@|2] l'unité sur votre marché. Plus de ports chez vous font baisser ce prix.",
    "german": "Der Transport kostet 1 Handelsmarine je [{TQ}|0] Einheiten, zu je @money![@@MMP@@|2] auf Ihrem Markt. Mehr Häfen im eigenen Land senken diesen Preis.",
    "spanish": "El transporte cuesta 1 de marina mercante por cada [{TQ}|0] unidades, a @money![@@MMP@@|2] cada una en tu mercado. Más puertos propios bajan ese precio.",
    "braz_por": "O transporte custa 1 de marinha mercante a cada [{TQ}|0] unidades, a @money![@@MMP@@|2] cada uma no seu mercado. Mais portos no seu país baixam esse preço.",
    "polish": "Transport kosztuje 1 marynarkę handlową na każde [{TQ}|0] jednostek, po @money![@@MMP@@|2] za sztukę na twoim rynku. Więcej portów w kraju obniża tę cenę.",
    "russian": "Перевозка требует 1 торговый корабль на каждые [{TQ}|0] ед. по цене @money![@@MMP@@|2] за штуку на вашем рынке. Больше портов в стране снижает эту цену.",
    "simp_chinese": "每[{TQ}|0]单位需要1单位商船，在你的市场中每单位@money![@@MMP@@|2]。本国港口越多，这个价格越低。",
    "japanese": "輸送には[{TQ}|0]単位ごとに商船1単位が必要で、あなたの市場では1単位@money![@@MMP@@|2]です。自国の港が多いほどこの価格は下がります。",
    "korean": "운송에는 [{TQ}|0]단위마다 상선 1단위가 필요하며, 당신의 시장에서 단위당 @money![@@MMP@@|2]입니다. 자국 항구가 많을수록 이 가격이 내려갑니다.",
    "turkish": "Nakliye her [{TQ}|0] birim için 1 Denizci Tüccar gerektirir, pazarınızda tanesi @money![@@MMP@@|2]. Ülkenizdeki limanlar arttıkça bu fiyat düşer.",
}
S["ST_T_HEADER"] = {
    "english": "#header Net to your treasury, per week#!",
    "french": "#header Net pour votre Trésor, par semaine#!",
    "german": "#header Netto für Ihre Landeskasse, pro Woche#!",
    "spanish": "#header Neto para tu Tesoro, por semana#!",
    "braz_por": "#header Saldo para o seu Tesouro, por semana#!",
    "polish": "#header Netto dla skarbca, na tydzień#!",
    "russian": "#header Итог для казны, в неделю#!",
    "simp_chinese": "#header 国库每周净额#!",
    "japanese": "#header 国庫の週収支#!",
    "korean": "#header 국고 주간 수지#!",
    "turkish": "#header Hazineye haftalık net#!",
}
S["ST_T_GOODS_LANE"] = {
    "english": "Goods you send: @money![@@T_GOODS_LANE@@|D+=] (after shipping)",
    "french": "Biens envoyés : @money![@@T_GOODS_LANE@@|D+=] (après transport)",
    "german": "Gesendete Waren: @money![@@T_GOODS_LANE@@|D+=] (nach Transport)",
    "spanish": "Bienes que envías: @money![@@T_GOODS_LANE@@|D+=] (tras el transporte)",
    "braz_por": "Mercadorias enviadas: @money![@@T_GOODS_LANE@@|D+=] (após o transporte)",
    "polish": "Wysyłane towary: @money![@@T_GOODS_LANE@@|D+=] (po transporcie)",
    "russian": "Отправляемые товары: @money![@@T_GOODS_LANE@@|D+=] (после перевозки)",
    "simp_chinese": "你输出的商品：@money![@@T_GOODS_LANE@@|D+=]（扣除运费后）",
    "japanese": "送る商品：@money![@@T_GOODS_LANE@@|D+=]（輸送費差引後）",
    "korean": "보내는 상품: @money![@@T_GOODS_LANE@@|D+=] (운송비 차감 후)",
    "turkish": "Gönderdiğiniz mallar: @money![@@T_GOODS_LANE@@|D+=] (nakliye sonrası)",
}
_GOODS_SENT = {k: v.split(":")[0].split("：")[0] for k, v in S["ST_T_GOODS_LANE"].items()}
S["ST_T_GOODS_LAND"] = {}
for lang, label in _GOODS_SENT.items():
    colon = {"french": " :", "simp_chinese": "：", "japanese": "："}.get(lang, ":")
    sp = "" if lang in ("simp_chinese", "japanese") else " "
    S["ST_T_GOODS_LAND"][lang] = f"{label.rstrip()}{colon}{sp}@money![@@T_MARGIN@@|D+=]"
S["ST_T_MONEY"] = {
    "english": "Money transfers: @money![@@T_MONEY@@|D+=]",
    "french": "Transferts d'argent : @money![@@T_MONEY@@|D+=]",
    "german": "Geldübereignungen: @money![@@T_MONEY@@|D+=]",
    "spanish": "Transferencias de dinero: @money![@@T_MONEY@@|D+=]",
    "braz_por": "Transferências de Dinheiro: @money![@@T_MONEY@@|D+=]",
    "polish": "Przekazy pieniężne: @money![@@T_MONEY@@|D+=]",
    "russian": "Передача денег: @money![@@T_MONEY@@|D+=]",
    "simp_chinese": "资金转让：@money![@@T_MONEY@@|D+=]",
    "japanese": "お金の譲渡：@money![@@T_MONEY@@|D+=]",
    "korean": "자금 양도: @money![@@T_MONEY@@|D+=]",
    "turkish": "Para Transferleri: @money![@@T_MONEY@@|D+=]",
}
_D_G = "[ArticleDraft.GetGoods.GetName]"
_D_Q = "[ArticleDraft.GetQuantity|0]"
_D_C = "[ArticleDraft.GetSecondOrTarget.GetNameNoFormatting]"
S["ST_D_HEADER"] = {lang: v.replace("[Article.GetGoods.GetName]", _D_G).replace("[Article.GetQuantity|0]", _D_Q)
                    .replace("[Article.GetTargetCountry.GetNameNoFormatting]", _D_C)
                    for lang, v in S["ST_A_HEADER"].items()}
_PP, _PH = "@money![@@D_PP1@@|2]", "@money![@@D_PH1@@|2]"
S["ST_D_MARGIN"] = {
    "english": f"Sale minus purchase: @money![@@D_MARGIN@@|D+=] ({_PP} vs {_PH} a unit, first-week prices)",
    "french": f"Vente moins achat : @money![@@D_MARGIN@@|D+=] ({_PP} contre {_PH} l'unité, prix de la première semaine)",
    "german": f"Verkauf minus Einkauf: @money![@@D_MARGIN@@|D+=] ({_PP} gegen {_PH} pro Einheit, Preise der ersten Woche)",
    "spanish": f"Venta menos compra: @money![@@D_MARGIN@@|D+=] ({_PP} frente a {_PH} por unidad, precios de la primera semana)",
    "braz_por": f"Venda menos compra: @money![@@D_MARGIN@@|D+=] ({_PP} contra {_PH} por unidade, preços da primeira semana)",
    "polish": f"Sprzedaż minus zakup: @money![@@D_MARGIN@@|D+=] ({_PP} wobec {_PH} za jednostkę, ceny z pierwszego tygodnia)",
    "russian": f"Продажа минус закупка: @money![@@D_MARGIN@@|D+=] ({_PP} против {_PH} за единицу, цены первой недели)",
    "simp_chinese": f"出售减购买：@money![@@D_MARGIN@@|D+=]（每单位{_PP}对{_PH}，首周价格）",
    "japanese": f"売却－購入：@money![@@D_MARGIN@@|D+=]（1単位あたり{_PP}対{_PH}、初週の価格）",
    "korean": f"판매 - 구매: @money![@@D_MARGIN@@|D+=] (단위당 {_PP} 대 {_PH}, 첫 주 가격)",
    "turkish": f"Satış eksi alış: @money![@@D_MARGIN@@|D+=] (birim başına {_PP} / {_PH}, ilk hafta fiyatları)",
}
_SM, _SL, _SH = "~@money![@@NEG_D_SHIP_MID@@|D+=]", "@money![@@NEG_D_SHIP_LO@@|D+=]", "@money![@@NEG_D_SHIP_HI@@|D+=]"
S["ST_D_SHIP_SEA"] = {
    "english": f"Shipping: {_SM} ({_SL} to {_SH} by route length, known once signed)",
    "french": f"Voie de navigation : {_SM} (de {_SL} à {_SH} selon la longueur de la route, connue à la signature)",
    "german": f"Schifffahrtsweg: {_SM} ({_SL} bis {_SH} je nach Routenlänge, bekannt nach Unterzeichnung)",
    "spanish": f"Ruta marítima: {_SM} (de {_SL} a {_SH} según la longitud de la ruta, conocida al firmar)",
    "braz_por": f"Via de Embarcações: {_SM} (de {_SL} a {_SH} conforme o comprimento da rota, conhecida ao assinar)",
    "polish": f"Szlak żeglugowy: {_SM} (od {_SL} do {_SH} zależnie od długości trasy, znanej po podpisaniu)",
    "russian": f"Маршрут поставок: {_SM} (от {_SL} до {_SH} в зависимости от длины маршрута, известной после подписания)",
    "simp_chinese": f"船运线路：{_SM}（视航线长度在{_SL}到{_SH}之间，签署后可知）",
    "japanese": f"航路：{_SM}（航路の長さにより{_SL}～{_SH}、締結後に確定）",
    "korean": f"항로: {_SM} (항로 길이에 따라 {_SL} ~ {_SH}, 체결 후 확정)",
    "turkish": f"Nakliye Rotası: {_SM} (rota uzunluğuna göre {_SL} ile {_SH} arası, imzadan sonra belli olur)",
}
S["ST_D_NO_PROFIT"] = {
    "english": "No quantity makes a profit.",
    "french": "Aucune quantité n'est rentable.",
    "german": "Keine Menge bringt Gewinn.",
    "spanish": "Ninguna cantidad da beneficio.",
    "braz_por": "Nenhuma quantidade dá lucro.",
    "polish": "Żadna ilość nie przynosi zysku.",
    "russian": "Ни одно количество не приносит прибыли.",
    "simp_chinese": "任何数量都无法盈利。",
    "japanese": "どの数量でも利益は出ません。",
    "korean": "어떤 수량으로도 이익이 나지 않습니다.",
    "turkish": "Hiçbir miktar kâr getirmiyor.",
}
_CG, _CC = "[Goods.GetName]", "[ArticleDraft.GetSecondOrTarget.GetNameNoFormatting]"
S["ST_C_TIP"] = {
    "english": f"The most you can earn a week sending {_CG} to {_CC}, at the most profitable quantity they accept (estimate). Picking it starts at that quantity.",
    "french": f"Le maximum que vous pouvez gagner par semaine en envoyant {_CG} à {_CC}, à la quantité la plus rentable qu'il accepte (estimation). Le choisir part de cette quantité.",
    "german": f"Das Meiste, was Sie pro Woche verdienen können, wenn Sie {_CG} an {_CC} senden, bei der profitabelsten Menge, die angenommen wird (Schätzung). Die Auswahl beginnt mit dieser Menge.",
    "spanish": f"Lo máximo que puedes ganar por semana enviando {_CG} a {_CC}, con la cantidad más rentable que acepta (estimación). Al elegirlo, empieza con esa cantidad.",
    "braz_por": f"O máximo que você pode ganhar por semana enviando {_CG} para {_CC}, na quantidade mais lucrativa que ele aceita (estimativa). Ao escolher, começa nessa quantidade.",
    "polish": f"Najwięcej, ile możesz zarobić tygodniowo, wysyłając {_CG} do: {_CC}, przy najbardziej opłacalnej akceptowanej ilości (szacunek). Wybór zaczyna od tej ilości.",
    "russian": f"Максимум, который можно заработать в неделю, отправляя {_CG} получателю {_CC}, при самом выгодном приемлемом количестве (оценка). При выборе ставится это количество.",
    "simp_chinese": f"向{_CC}输送{_CG}每周最多可赚取的金额，按对方接受的最有利数量计算（估算）。选择后将从该数量开始。",
    "japanese": f"{_CC}へ{_CG}を送って週に稼げる最大額です。相手が受け入れる最も利益の出る数量で計算します（推定）。選ぶとその数量から始まります。",
    "korean": f"{_CC}에게 {_CG}을(를) 보내 주당 벌 수 있는 최대 금액입니다. 상대가 받아들이는 가장 이익이 큰 수량 기준(추정). 선택하면 그 수량으로 시작합니다.",
    "turkish": f"{_CC} ülkesine {_CG} göndererek haftada kazanabileceğiniz en yüksek tutar, kabul edilen en kârlı miktarda (tahmin). Seçince bu miktarla başlar.",
}
# A good the player already sends this partner (2026-12-02, xh on the
# Workshop): the draft's tooltip line and the card's, shown only then.
_Q0D, _Q0C, _DY = "[@@Q0_D@@|0]", "[@@Q0_C@@|0]", "@money![@@D_STACK@@|D+=]"
S["ST_D_STACK"] = {
    "english": f"Already sent to {_D_C}: {_Q0D} a week. This deal changes what that transfer earns by {_DY}.",
    "french": f"Déjà envoyé à {_D_C} : {_Q0D} par semaine. Cet accord change ce que ce transfert rapporte de {_DY}.",
    "german": f"Bereits an {_D_C} gesendet: {_Q0D} pro Woche. Dieses Abkommen ändert den Ertrag dieser Übereignung um {_DY}.",
    "spanish": f"Ya enviado a {_D_C}: {_Q0D} por semana. Este acuerdo cambia lo que rinde esa transferencia en {_DY}.",
    "braz_por": f"Já enviado para {_D_C}: {_Q0D} por semana. Este acordo altera o que essa transferência rende em {_DY}.",
    "polish": f"Już wysyłane do {_D_C}: {_Q0D} na tydzień. Ta umowa zmienia zysk z tego transferu o {_DY}.",
    "russian": f"Уже отправляется получателю {_D_C}: {_Q0D} в неделю. Эта сделка меняет доход от той передачи на {_DY}.",
    "simp_chinese": f"已向{_D_C}输送：每周{_Q0D}。本协议使那项输送的收益变化{_DY}。",
    "japanese": f"{_D_C}へ送付済み：週{_Q0D}。この取り決めにより、その譲渡の収益が{_DY}変わります。",
    "korean": f"{_D_C}에게 이미 보내는 양: 주당 {_Q0D}. 이 협정으로 그 양도의 수익이 {_DY}만큼 바뀝니다.",
    "turkish": f"{_D_C} ülkesine zaten gönderilen: haftada {_Q0D}. Bu anlaşma o transferin kazancını {_DY} değiştirir.",
}
S["ST_C_STACK"] = {
    "english": f"You already send them {_Q0C} a week. The figure is what both transfers earn together beyond that one alone.",
    "french": f"Vous leur en envoyez déjà {_Q0C} par semaine. Le montant est ce que les deux transferts rapportent ensemble en plus du premier seul.",
    "german": f"Sie senden bereits {_Q0C} pro Woche. Der Betrag ist, was beide Übereignungen zusammen mehr einbringen als die erste allein.",
    "spanish": f"Ya les envías {_Q0C} por semana. La cifra es lo que ambas transferencias ganan juntas por encima de la primera sola.",
    "braz_por": f"Você já envia {_Q0C} por semana. O valor é o que as duas transferências rendem juntas além da primeira sozinha.",
    "polish": f"Już wysyłasz im {_Q0C} na tydzień. Kwota to tyle, ile oba transfery dają razem ponad pierwszy sam.",
    "russian": f"Вы уже отправляете им {_Q0C} в неделю. Сумма показывает, сколько обе передачи вместе дают сверх первой.",
    "simp_chinese": f"你已每周向对方输送{_Q0C}。此数额是两项输送合计比原有一项多赚的金额。",
    "japanese": f"すでに週{_Q0C}を送っています。この額は、2つの譲渡を合わせて元の1つより多く稼げる分です。",
    "korean": f"이미 주당 {_Q0C}을(를) 보내고 있습니다. 이 금액은 두 양도를 합쳐 기존 하나보다 더 버는 몫입니다.",
    "turkish": f"Onlara zaten haftada {_Q0C} gönderiyorsunuz. Tutar, iki transferin birlikte ilkinden fazla kazandırdığı kısımdır.",
}
# The same good sent to OTHER countries (2026-12-02, measured on Spain's
# archives): the deal raises our price for those units too.
_QXD, _QXC, _DX = "[@@QX_D@@|0]", "[@@QX_C@@|0]", "@money![@@D_CROSS@@|D+=]"
S["ST_D_CROSS"] = {
    "english": f"Already sent to other countries: {_QXD} a week. This deal changes what those transfers earn by {_DX}.",
    "french": f"Déjà envoyé à d'autres pays : {_QXD} par semaine. Cet accord change ce que ces transferts rapportent de {_DX}.",
    "german": f"Bereits an andere Länder gesendet: {_QXD} pro Woche. Dieses Abkommen ändert den Ertrag dieser Übereignungen um {_DX}.",
    "spanish": f"Ya enviado a otros países: {_QXD} por semana. Este acuerdo cambia lo que rinden esas transferencias en {_DX}.",
    "braz_por": f"Já enviado para outros países: {_QXD} por semana. Este acordo altera o que essas transferências rendem em {_DX}.",
    "polish": f"Już wysyłane do innych krajów: {_QXD} na tydzień. Ta umowa zmienia zysk z tych transferów o {_DX}.",
    "russian": f"Уже отправляется в другие страны: {_QXD} в неделю. Эта сделка меняет доход от тех передач на {_DX}.",
    "simp_chinese": f"已向其他国家输送：每周{_QXD}。本协议使那些输送的收益变化{_DX}。",
    "japanese": f"他国へ送付済み：週{_QXD}。この取り決めにより、それらの譲渡の収益が{_DX}変わります。",
    "korean": f"다른 나라에 이미 보내는 양: 주당 {_QXD}. 이 협정으로 그 양도들의 수익이 {_DX}만큼 바뀝니다.",
    "turkish": f"Diğer ülkelere zaten gönderilen: haftada {_QXD}. Bu anlaşma o transferlerin kazancını {_DX} değiştirir.",
}
S["ST_C_CROSS"] = {
    "english": f"You already send {_QXC} a week to other countries. The figure takes off what this deal costs those transfers.",
    "french": f"Vous en envoyez déjà {_QXC} par semaine à d'autres pays. Le montant déduit ce que cet accord coûte à ces transferts.",
    "german": f"Sie senden bereits {_QXC} pro Woche an andere Länder. Der Betrag zieht ab, was dieses Abkommen jene Übereignungen kostet.",
    "spanish": f"Ya envías {_QXC} por semana a otros países. La cifra descuenta lo que este acuerdo cuesta a esas transferencias.",
    "braz_por": f"Você já envia {_QXC} por semana para outros países. O valor desconta o que este acordo custa a essas transferências.",
    "polish": f"Już wysyłasz {_QXC} na tydzień do innych krajów. Kwota uwzględnia, ile ta umowa kosztuje te transfery.",
    "russian": f"Вы уже отправляете {_QXC} в неделю в другие страны. Из суммы вычтено, во что эта сделка обходится тем передачам.",
    "simp_chinese": f"你已每周向其他国家输送{_QXC}。此数额已扣除本协议给那些输送带来的损失。",
    "japanese": f"すでに他国へ週{_QXC}を送っています。この額は、この取り決めがそれらの譲渡に与える損失を差し引いたものです。",
    "korean": f"이미 다른 나라에 주당 {_QXC}을(를) 보내고 있습니다. 이 금액은 이 협정이 그 양도들에 주는 손실을 뺀 값입니다.",
    "turkish": f"Diğer ülkelere zaten haftada {_QXC} gönderiyorsunuz. Tutar, bu anlaşmanın o transferlere maliyeti düşülerek hesaplanır.",
}
S["ST_BEST_TIP"] = {
    "english": "Set the quantity to the most profitable volume.",
    "french": "Règle la quantité sur le volume le plus rentable.",
    "german": "Setzt die Menge auf das profitabelste Volumen.",
    "spanish": "Ajusta la cantidad al volumen más rentable.",
    "braz_por": "Define a quantidade para o volume mais lucrativo.",
    "polish": "Ustawia ilość na najbardziej opłacalną.",
    "russian": "Устанавливает самое выгодное количество.",
    "simp_chinese": "将数量设为最有利可图的规模。",
    "japanese": "数量を最も利益の出る量に設定します。",
    "korean": "수량을 가장 이익이 큰 양으로 설정합니다.",
    "turkish": "Miktarı en kârlı hacme ayarlar.",
}
S["ST_BEST_TIP_GAIN"] = {
    "english": "Profit per week, about:",
    "french": "Bénéfice par semaine, environ :",
    "german": "Gewinn pro Woche, etwa:",
    "spanish": "Beneficio por semana, aprox.:",
    "braz_por": "Lucro por semana, aprox.:",
    "polish": "Zysk tygodniowo, około:",
    "russian": "Прибыль в неделю, около:",
    "simp_chinese": "每周利润约为：",
    "japanese": "週の利益、約：",
    "korean": "주간 이익, 약:",
    "turkish": "Haftalık kâr, yaklaşık:",
}
S["ST_BTN_BEST"] = {
    "english": "Best", "french": "Optimal", "german": "Optimal", "spanish": "Óptimo",
    "braz_por": "Ótimo", "polish": "Optimum", "russian": "Оптимум", "simp_chinese": "最优",
    "japanese": "最適", "korean": "최적", "turkish": "En iyi",
}
S["ST_BTN_MAX"] = {
    "english": "Max", "french": "Max", "german": "Max", "spanish": "Máx.",
    "braz_por": "Máx.", "polish": "Maks.", "russian": "Макс.", "simp_chinese": "最大",
    "japanese": "最大", "korean": "최대", "turkish": "Maks.",
}
_NET_SHORT = {"english": "Net", "french": "Net", "german": "Netto", "spanish": "Neto", "braz_por": "Saldo",
              "polish": "Netto", "russian": "Итог", "simp_chinese": "净额", "japanese": "収支",
              "korean": "수지", "turkish": "Net"}
for key, x in (("ST_ROW_A_LANE", "@money![@@A_NET_LANE@@|D+=]"), ("ST_ROW_A_LAND", "@money![@@A_NET_LAND@@|D+=]"),
               ("ST_ROW_T_LANE", "@money![@@T_NET_LANE@@|D+=]"), ("ST_ROW_T_LAND", "@money![@@T_NET_LAND@@|D+=]"),
               ("ST_ROW_D_LAND", "@money![@@D_NET_LAND@@|D+=]"), ("ST_ROW_D_SEA", "~@money![@@D_NET_MID@@|D+=]")):
    S[key] = {lang: f"{label} {x}" for lang, label in _NET_SHORT.items()}
S["ST_NO_SHIPPING"] = {
    "english": "No shipping", "french": "Sans transport", "german": "Kein Transport", "spanish": "Sin transporte",
    "braz_por": "Sem transporte", "polish": "Bez transportu", "russian": "Без перевозки", "simp_chinese": "无需船运",
    "japanese": "輸送不要", "korean": "운송 없음", "turkish": "Nakliye yok",
}
S["SMART_TRADE_OVERLAND_TT"] = {
    "english": "Your markets border each other: goods transfers go overland and pay no shipping.",
    "french": "Vos marchés se touchent : les transferts de marchandises passent par voie terrestre et ne paient aucun transport.",
    "german": "Ihre Märkte grenzen aneinander: Warenübereignungen gehen über Land und zahlen keinen Transport.",
    "spanish": "Tus mercados son vecinos: las transferencias de bienes van por tierra y no pagan transporte.",
    "braz_por": "Seus mercados são vizinhos: as transferências de mercadorias vão por terra e não pagam transporte.",
    "polish": "Wasze rynki graniczą ze sobą: transfery towarów idą lądem i nie płacą za transport.",
    "russian": "Ваши рынки граничат: передача товаров идёт по суше без оплаты перевозки.",
    "simp_chinese": "你们的市场相邻：商品输送走陆路，无需支付运费。",
    "japanese": "市場が隣接しています。商品の譲渡は陸路で行われ、輸送費はかかりません。",
    "korean": "두 시장이 맞닿아 있습니다. 상품 양도는 육로로 이뤄지며 운송비가 없습니다.",
    "turkish": "Pazarlarınız komşu: mal transferleri karadan gider ve nakliye ödemez.",
}
_SEC = "[ArticleDraft.GetSecondOrTarget.GetNameNoFormatting]"
_FIR = "[ArticleDraft.GetFirstOrSource.GetNameNoFormatting]"
S["SMART_TRADE_MAX_SEND_TT"] = {
    "english": f"Set the quantity to [@@D_QMAX_SEND@@|0], filling {_SEC}'s shortage without going over your surplus.",
    "french": f"Règle la quantité sur [@@D_QMAX_SEND@@|0] : comble la pénurie de {_SEC} sans dépasser votre excédent.",
    "german": f"Setzt die Menge auf [@@D_QMAX_SEND@@|0]: deckt die Knappheit von {_SEC}, ohne Ihren Überschuss zu überschreiten.",
    "spanish": f"Ajusta la cantidad a [@@D_QMAX_SEND@@|0]: cubre la escasez de {_SEC} sin pasar de tu excedente.",
    "braz_por": f"Define a quantidade para [@@D_QMAX_SEND@@|0]: cobre a escassez de {_SEC} sem passar do seu excedente.",
    "polish": f"Ustawia ilość na [@@D_QMAX_SEND@@|0]: pokrywa niedobór u odbiorcy ({_SEC}) bez przekraczania twojej nadwyżki.",
    "russian": f"Устанавливает количество [@@D_QMAX_SEND@@|0]: покрывает дефицит получателя ({_SEC}), не превышая ваш излишек.",
    "simp_chinese": f"将数量设为[@@D_QMAX_SEND@@|0]：填补{_SEC}的短缺，且不超过你的盈余。",
    "japanese": f"数量を[@@D_QMAX_SEND@@|0]に設定します。あなたの余剰を超えずに{_SEC}の不足を埋めます。",
    "korean": f"수량을 [@@D_QMAX_SEND@@|0](으)로 설정합니다. 당신의 잉여를 넘지 않고 {_SEC}의 품귀를 채웁니다.",
    "turkish": f"Miktarı [@@D_QMAX_SEND@@|0] yapar: fazlanızı aşmadan {_SEC} kıtlığını kapatır.",
}
S["SMART_TRADE_ACCEPT_SEND_TT"] = {
    "english": "Set the quantity for the highest acceptance, at the best profit or the smallest loss.",
    "french": "Règle la quantité pour l'acceptation la plus haute, au meilleur bénéfice ou à la plus petite perte.",
    "german": "Setzt die Menge auf die höchste Akzeptanz, mit dem besten Gewinn oder dem kleinsten Verlust.",
    "spanish": "Ajusta la cantidad para la máxima aceptación, con el mayor beneficio o la menor pérdida.",
    "braz_por": "Define a quantidade para a maior aceitação, com o maior lucro ou o menor prejuízo.",
    "polish": "Ustawia ilość na najwyższą akceptację, przy największym zysku lub najmniejszej stracie.",
    "russian": "Устанавливает количество с наибольшей приемлемостью, при наибольшей прибыли или наименьшем убытке.",
    "simp_chinese": "将数量设为接受度最高的值，同时利润最大或亏损最小。",
    "japanese": "受諾が最も高くなる数量に設定します。利益は最大、または損失は最小です。",
    "korean": "수용도가 가장 높은 수량으로 설정합니다. 이익은 최대, 손실은 최소로.",
    "turkish": "Miktarı en yüksek kabule ayarlar, en iyi kârla ya da en küçük zararla.",
}
S["SMART_TRADE_MAX_RECV_TT"] = {
    "english": f"Set the quantity to [@@D_QMAX_RECV@@|0], filling your shortage without going over what {_FIR} spares.",
    "french": f"Règle la quantité sur [@@D_QMAX_RECV@@|0] : comble votre pénurie sans dépasser ce que {_FIR} peut céder.",
    "german": f"Setzt die Menge auf [@@D_QMAX_RECV@@|0]: deckt Ihre Knappheit, ohne mehr zu verlangen, als {_FIR} entbehren kann.",
    "spanish": f"Ajusta la cantidad a [@@D_QMAX_RECV@@|0]: cubre tu escasez sin pasar de lo que {_FIR} puede ceder.",
    "braz_por": f"Define a quantidade para [@@D_QMAX_RECV@@|0]: cobre sua escassez sem passar do que {_FIR} pode ceder.",
    "polish": f"Ustawia ilość na [@@D_QMAX_RECV@@|0]: pokrywa twój niedobór bez przekraczania tego, co może oddać nadawca ({_FIR}).",
    "russian": f"Устанавливает количество [@@D_QMAX_RECV@@|0]: покрывает ваш дефицит, не превышая того, что может отдать отправитель ({_FIR}).",
    "simp_chinese": f"将数量设为[@@D_QMAX_RECV@@|0]：填补你的短缺，且不超过{_FIR}能提供的量。",
    "japanese": f"数量を[@@D_QMAX_RECV@@|0]に設定します。{_FIR}が出せる量を超えずにあなたの不足を埋めます。",
    "korean": f"수량을 [@@D_QMAX_RECV@@|0](으)로 설정합니다. {_FIR}이(가) 내줄 수 있는 양을 넘지 않고 당신의 품귀를 채웁니다.",
    "turkish": f"Miktarı [@@D_QMAX_RECV@@|0] yapar: {_FIR} ülkesinin verebileceğini aşmadan kıtlığınızı kapatır.",
}
S["SMART_TRADE_ACCEPT_RECV_TT"] = {
    "english": "Set the quantity to [@@HAPPY_Q_DRAFT_RECV@@|0] for the highest acceptance.",
    "french": "Règle la quantité sur [@@HAPPY_Q_DRAFT_RECV@@|0] pour l'acceptation la plus haute.",
    "german": "Setzt die Menge auf [@@HAPPY_Q_DRAFT_RECV@@|0] für die höchste Akzeptanz.",
    "spanish": "Ajusta la cantidad a [@@HAPPY_Q_DRAFT_RECV@@|0] para la máxima aceptación.",
    "braz_por": "Define a quantidade para [@@HAPPY_Q_DRAFT_RECV@@|0] para a maior aceitação.",
    "polish": "Ustawia ilość na [@@HAPPY_Q_DRAFT_RECV@@|0] dla najwyższej akceptacji.",
    "russian": "Устанавливает количество [@@HAPPY_Q_DRAFT_RECV@@|0] для наибольшей приемлемости.",
    "simp_chinese": "将数量设为[@@HAPPY_Q_DRAFT_RECV@@|0]，接受度最高。",
    "japanese": "受諾が最も高くなるよう数量を[@@HAPPY_Q_DRAFT_RECV@@|0]に設定します。",
    "korean": "수용도가 가장 높도록 수량을 [@@HAPPY_Q_DRAFT_RECV@@|0](으)로 설정합니다.",
    "turkish": "En yüksek kabul için miktarı [@@HAPPY_Q_DRAFT_RECV@@|0] yapar.",
}
S["SMART_TRADE_TREATIES_TT"] = {
    "english": "#header Net treaty income#!\nGoods you send: @money![@@P_TRADE@@|D+=]\nShipping lane costs: @money![@@NEG_P_SHIP@@|D+=] (estimate)\nMoney transfers: @money![@@P_MONEY@@|D+=]\nShipping is paid in merchant marine at your market price; more ports lower it.\nSee the outliner's treaty list for details.",
    "french": "#header Revenu net des traités#!\nBiens envoyés : @money![@@P_TRADE@@|D+=]\nCoût des voies de navigation : @money![@@NEG_P_SHIP@@|D+=] (estimation)\nTransferts d'argent : @money![@@P_MONEY@@|D+=]\nLe transport se paie en marine marchande au prix de votre marché ; plus de ports le font baisser.\nDétails dans la liste des traités du tableau de bord.",
    "german": "#header Nettoeinnahmen aus Verträgen#!\nGesendete Waren: @money![@@P_TRADE@@|D+=]\nKosten der Schifffahrtswege: @money![@@NEG_P_SHIP@@|D+=] (Schätzung)\nGeldübereignungen: @money![@@P_MONEY@@|D+=]\nDer Transport wird in Handelsmarine zu Ihrem Marktpreis bezahlt; mehr Häfen senken ihn.\nDetails in der Vertragsliste der Pinnwand.",
    "spanish": "#header Ingreso neto de tratados#!\nBienes que envías: @money![@@P_TRADE@@|D+=]\nCoste de rutas marítimas: @money![@@NEG_P_SHIP@@|D+=] (estimación)\nTransferencias de dinero: @money![@@P_MONEY@@|D+=]\nEl transporte se paga en marina mercante al precio de tu mercado; más puertos lo abaratan.\nDetalles en la lista de tratados del esquematizador.",
    "braz_por": "#header Receita líquida de tratados#!\nMercadorias enviadas: @money![@@P_TRADE@@|D+=]\nCusto das Vias de Embarcações: @money![@@NEG_P_SHIP@@|D+=] (estimativa)\nTransferências de Dinheiro: @money![@@P_MONEY@@|D+=]\nO transporte é pago em marinha mercante ao preço do seu mercado; mais portos o barateiam.\nDetalhes na lista de tratados dos Destaques.",
    "polish": "#header Dochód netto z traktatów#!\nWysyłane towary: @money![@@P_TRADE@@|D+=]\nKoszt szlaków żeglugowych: @money![@@NEG_P_SHIP@@|D+=] (szacunek)\nPrzekazy pieniężne: @money![@@P_MONEY@@|D+=]\nTransport opłaca się marynarką handlową po cenie twojego rynku; więcej portów ją obniża.\nSzczegóły na liście traktatów w Przyborniku.",
    "russian": "#header Чистый доход по договорам#!\nОтправляемые товары: @money![@@P_TRADE@@|D+=]\nРасходы на маршруты поставок: @money![@@NEG_P_SHIP@@|D+=] (оценка)\nПередача денег: @money![@@P_MONEY@@|D+=]\nПеревозка оплачивается торговыми кораблями по цене вашего рынка; больше портов снижает её.\nПодробности в списке договоров в Планировщике.",
    "simp_chinese": "#header 条约净收入#!\n你输出的商品：@money![@@P_TRADE@@|D+=]\n船运线路费用：@money![@@NEG_P_SHIP@@|D+=]（估算）\n资金转让：@money![@@P_MONEY@@|D+=]\n运费以你市场价格的商船支付；港口越多越便宜。\n详情见概览窗口中的条约列表。",
    "japanese": "#header 条約の純収入#!\n送る商品：@money![@@P_TRADE@@|D+=]\n航路の費用：@money![@@NEG_P_SHIP@@|D+=]（推定）\nお金の譲渡：@money![@@P_MONEY@@|D+=]\n輸送費は自国市場価格の商船で支払います。港が多いほど安くなります。\n詳細はアウトライナーの条約一覧へ。",
    "korean": "#header 조약 순수입#!\n보내는 상품: @money![@@P_TRADE@@|D+=]\n항로 비용: @money![@@NEG_P_SHIP@@|D+=] (추정)\n자금 양도: @money![@@P_MONEY@@|D+=]\n운송비는 자국 시장 가격의 상선으로 지불합니다. 항구가 많을수록 싸집니다.\n자세한 내용은 아웃라이너의 조약 목록을 보세요.",
    "turkish": "#header Net antlaşma geliri#!\nGönderdiğiniz mallar: @money![@@P_TRADE@@|D+=]\nNakliye rotası maliyeti: @money![@@NEG_P_SHIP@@|D+=] (tahmin)\nPara Transferleri: @money![@@P_MONEY@@|D+=]\nNakliye, pazar fiyatınızdan Denizci Tüccar ile ödenir; daha çok liman fiyatı düşürür.\nAyrıntılar Yan Bilgi'deki antlaşma listesinde.",
}
# --- "Goods transfer losing money" toast (common/messages/st_alert_messages.txt) ---
# The (ST) tag goes on the Message Settings group only (CLAUDE.md, tagging rule).
S["st_treaty_article_losing_group"] = {
    "english": '(ST) Goods Transfer Losing Money',
    "french": '(ST) Transfert de marchandises à perte',
    "german": '(ST) Warenübereignung mit Verlust',
    "spanish": '(ST) Transferencia de bienes con pérdidas',
    "braz_por": '(ST) Transferência de Mercadorias com prejuízo',
    "polish": '(ST) Transfer towarów przynosi straty',
    "russian": '(ST) Убыточная передача товаров',
    "simp_chinese": '(ST) 亏损的商品输送',
    "japanese": '(ST) 赤字の商品の譲渡',
    "korean": '(ST) 손실 중인 상품 양도',
    "turkish": '(ST) Zarar eden mal transferi',
}
S["notification_st_treaty_article_losing_name"] = {
    "english": "[SCOPE.sGoods('st_tna_goods').GetName] to [SCOPE.sC('st_tna_partner').GetNameNoFormatting] is losing money",
    "french": "[SCOPE.sGoods('st_tna_goods').GetName] vers [SCOPE.sC('st_tna_partner').GetNameNoFormatting] est à perte",
    "german": "[SCOPE.sGoods('st_tna_goods').GetName] an [SCOPE.sC('st_tna_partner').GetNameNoFormatting] macht Verlust",
    "spanish": "[SCOPE.sGoods('st_tna_goods').GetName] a [SCOPE.sC('st_tna_partner').GetNameNoFormatting] da pérdidas",
    "braz_por": "[SCOPE.sGoods('st_tna_goods').GetName] para [SCOPE.sC('st_tna_partner').GetNameNoFormatting] está dando prejuízo",
    "polish": "[SCOPE.sGoods('st_tna_goods').GetName], odbiorca: [SCOPE.sC('st_tna_partner').GetNameNoFormatting], przynosi straty",
    "russian": "[SCOPE.sGoods('st_tna_goods').GetName], получатель: [SCOPE.sC('st_tna_partner').GetNameNoFormatting], приносит убытки",
    "simp_chinese": "输送至[SCOPE.sC('st_tna_partner').GetNameNoFormatting]的[SCOPE.sGoods('st_tna_goods').GetName]正在亏损",
    "japanese": "[SCOPE.sC('st_tna_partner').GetNameNoFormatting]への[SCOPE.sGoods('st_tna_goods').GetName]が赤字です",
    "korean": "[SCOPE.sC('st_tna_partner').GetNameNoFormatting]에 보내는 [SCOPE.sGoods('st_tna_goods').GetName]이(가) 손실 중입니다",
    "turkish": "[SCOPE.sGoods('st_tna_goods').GetName], alıcı: [SCOPE.sC('st_tna_partner').GetNameNoFormatting], zarar ediyor",
}
S["notification_st_treaty_article_losing_desc"] = {
    "english": "Sending [SCOPE.sGoods('st_tna_goods').GetName] to [SCOPE.sC('st_tna_partner').GetNameNoFormatting] has lost money for 6 months in a row: about @money![SCOPE.GetValue('st_tna_loss')|0] a week now. Renegotiate the treaty to drop this good, or cancel the treaty.",
    "french": "Envoyer [SCOPE.sGoods('st_tna_goods').GetName] vers [SCOPE.sC('st_tna_partner').GetNameNoFormatting] est à perte depuis 6 mois d'affilée : environ @money![SCOPE.GetValue('st_tna_loss')|0] par semaine actuellement. Renégociez le traité pour retirer ce bien, ou annulez le traité.",
    "german": "[SCOPE.sGoods('st_tna_goods').GetName] an [SCOPE.sC('st_tna_partner').GetNameNoFormatting] zu senden macht seit 6 Monaten in Folge Verlust: derzeit etwa @money![SCOPE.GetValue('st_tna_loss')|0] pro Woche. Verhandeln Sie den Vertrag neu, um diese Ware zu streichen, oder kündigen Sie ihn.",
    "spanish": "Enviar [SCOPE.sGoods('st_tna_goods').GetName] a [SCOPE.sC('st_tna_partner').GetNameNoFormatting] lleva 6 meses seguidos dando pérdidas: unas @money![SCOPE.GetValue('st_tna_loss')|0] por semana ahora. Renegocia el tratado para quitar este bien o cancélalo.",
    "braz_por": "Enviar [SCOPE.sGoods('st_tna_goods').GetName] para [SCOPE.sC('st_tna_partner').GetNameNoFormatting] está dando prejuízo há 6 meses seguidos: cerca de @money![SCOPE.GetValue('st_tna_loss')|0] por semana agora. Renegocie o tratado para retirar este bem ou cancele o tratado.",
    "polish": "Wysyłanie towaru [SCOPE.sGoods('st_tna_goods').GetName] (odbiorca: [SCOPE.sC('st_tna_partner').GetNameNoFormatting]) przynosi straty od 6 miesięcy z rzędu: obecnie ok. @money![SCOPE.GetValue('st_tna_loss')|0] na tydzień. Renegocjuj traktat, aby usunąć ten towar, albo go zerwij.",
    "russian": "Передача товара [SCOPE.sGoods('st_tna_goods').GetName] (получатель: [SCOPE.sC('st_tna_partner').GetNameNoFormatting]) убыточна 6 месяцев подряд: сейчас около @money![SCOPE.GetValue('st_tna_loss')|0] в неделю. Пересмотрите договор, чтобы убрать этот товар, или расторгните его.",
    "simp_chinese": "向[SCOPE.sC('st_tna_partner').GetNameNoFormatting]输送[SCOPE.sGoods('st_tna_goods').GetName]已连续6个月亏损：目前每周约@money![SCOPE.GetValue('st_tna_loss')|0]。重新谈判条约以移除此商品，或取消条约。",
    "japanese": "[SCOPE.sC('st_tna_partner').GetNameNoFormatting]への[SCOPE.sGoods('st_tna_goods').GetName]の譲渡は6か月連続で赤字です：現在、週約@money![SCOPE.GetValue('st_tna_loss')|0]。条約を再交渉してこの商品を外すか、条約を破棄してください。",
    "korean": "[SCOPE.sC('st_tna_partner').GetNameNoFormatting]에 [SCOPE.sGoods('st_tna_goods').GetName]을(를) 보내는 양도가 6개월 연속 손실 중입니다: 현재 주당 약 @money![SCOPE.GetValue('st_tna_loss')|0]. 조약을 재협상해 이 상품을 빼거나 조약을 취소하세요.",
    "turkish": "[SCOPE.sGoods('st_tna_goods').GetName] malını [SCOPE.sC('st_tna_partner').GetNameNoFormatting] ülkesine göndermek 6 aydır üst üste zarar ediyor: şu anda haftada yaklaşık @money![SCOPE.GetValue('st_tna_loss')|0]. Bu malı çıkarmak için antlaşmayı yeniden müzakere edin ya da antlaşmayı iptal edin.",
}
S["notification_st_treaty_article_losing_tooltip"] = {
    "english": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "french": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "german": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "spanish": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "braz_por": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "polish": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "russian": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "simp_chinese": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "japanese": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "korean": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
    "turkish": '#header $notification_st_treaty_article_losing_name$#!\n$TOOLTIP_DELIMITER$\n$notification_st_treaty_article_losing_desc$',
}

# --- Trade recommender (tools/gen_st_recommender.py; market panel, Trade tab) ---
# No profit threshold: any profitable deal can be a row (Damien, 2026-11-13).
# "Goods Transfer" is vanilla's own article name (goods_transfer) per language.
S["ST_REC_HEADER"] = {
    "english": "(ST) Suggested goods transfers",
    "french": "(ST) Transferts de marchandises suggérés",
    "german": "(ST) Vorgeschlagene Warenübereignungen",
    "spanish": "(ST) Transferencias de bienes sugeridas",
    "braz_por": "(ST) Transferências de Mercadorias sugeridas",
    "polish": "(ST) Sugerowane transfery towarów",
    "russian": "(ST) Предлагаемые передачи товаров",
    "simp_chinese": "(ST) 建议的商品输送",
    "japanese": "(ST) おすすめの商品の譲渡",
    "korean": "(ST) 추천 상품 양도",
    "turkish": "(ST) Önerilen mal transferleri",
}
S["ST_REC_HEADER_TT"] = {
    "english": "The 5 most profitable goods transfers you could propose now, recomputed every month: weekly profit estimated from first-week prices, at the best quantity the partner fully accepts.\nOnly profitable deals, goods your market has 10 or more spare of, and partners you are not at war with.\nIn brackets: the partner's base acceptance before any article (hover for details). Partners below 0 are left out once known, from their first month.",
    "french": "Les 5 transferts de marchandises les plus rentables que vous pourriez proposer, recalculés chaque mois : profit hebdomadaire estimé aux prix de la première semaine, à la meilleure quantité que le partenaire accepte pleinement.\nSeulement les transferts rentables, les biens dont votre marché a au moins 10 en surplus et les partenaires avec qui vous n'êtes pas en guerre.\nEntre parenthèses : l'acceptation de base du partenaire avant tout article (survolez pour le détail). Les partenaires sous 0 sont exclus une fois leur chiffre connu, dès leur premier mois.",
    "german": "Die 5 profitabelsten Warenübereignungen, die Sie jetzt vorschlagen könnten, jeden Monat neu berechnet: wöchentlicher Gewinn, geschätzt zu den Preisen der ersten Woche, bei der besten Menge, die der Partner voll akzeptiert.\nNur gewinnbringende Übereignungen, Waren, von denen Ihr Markt mindestens 10 übrig hat, und Partner, mit denen Sie nicht im Krieg sind.\nIn Klammern: die Grundakzeptanz des Partners vor jedem Artikel (Details beim Überfahren). Partner unter 0 werden ausgelassen, sobald ihr Wert bekannt ist, ab ihrem ersten Monat.",
    "spanish": "Las 5 transferencias de bienes más rentables que podrías proponer ahora, recalculadas cada mes: beneficio semanal estimado con los precios de la primera semana, a la mejor cantidad que el socio acepta por completo.\nSolo transferencias rentables, bienes de los que tu mercado tiene al menos 10 de sobra y socios con los que no estás en guerra.\nEntre paréntesis: la aceptación base del socio antes de cualquier artículo (pasa el cursor para el detalle). Los socios por debajo de 0 se omiten una vez conocida su cifra, desde su primer mes.",
    "braz_por": "As 5 transferências de mercadorias mais lucrativas que você poderia propor agora, recalculadas todo mês: lucro semanal estimado pelos preços da primeira semana, na melhor quantidade que o parceiro aceita totalmente.\nSó transferências lucrativas, mercadorias das quais seu mercado tem pelo menos 10 de sobra e parceiros com quem você não está em guerra.\nEntre parênteses: a aceitação base do parceiro antes de qualquer artigo (passe o cursor para detalhes). Parceiros abaixo de 0 ficam de fora quando o valor é conhecido, a partir do primeiro mês.",
    "polish": "5 najbardziej opłacalnych transferów towarów, które możesz teraz zaproponować, przeliczanych co miesiąc: tygodniowy zysk szacowany po cenach z pierwszego tygodnia, przy najlepszej ilości, którą partner w pełni akceptuje.\nTylko opłacalne transfery, towary, których twój rynek ma co najmniej 10 nadwyżki, i partnerzy, z którymi nie prowadzisz wojny.\nW nawiasie: bazowa akceptacja partnera przed jakimkolwiek artykułem (najedź, by zobaczyć szczegóły). Partnerzy poniżej 0 są pomijani, gdy ich wartość jest znana, od ich pierwszego miesiąca.",
    "russian": "5 самых выгодных передач товаров, которые можно предложить сейчас, пересчитываются каждый месяц: недельная прибыль по ценам первой недели при лучшем объёме, который партнёр полностью принимает.\nТолько прибыльные передачи, товары, которых на вашем рынке в избытке не меньше 10, и партнёры, с которыми вы не воюете.\nВ скобках: базовое одобрение партнёра до любых статей (наведите для подробностей). Партнёры ниже 0 исключаются, когда их значение известно, с их первого месяца.",
    "simp_chinese": "你现在可以提议的5项最赚钱的商品输送，每月重新计算：按首周价格估算的每周利润，数量为对方完全接受的最优数量。\n只包括有利润的输送、你的市场有至少10单位盈余的商品，以及未与你交战的伙伴。\n括号内：在加入任何条款之前伙伴的基础接受度（悬停查看详情）。一旦得知数值（其第一个月起），低于0的伙伴将被排除。",
    "japanese": "今提案できる最も利益の大きい商品の譲渡5件。毎月再計算：第1週の価格で推定した週利益、相手が完全に受け入れる最適な量。\n利益が出る譲渡、自国市場に10以上の余剰がある商品、戦争中でない相手のみ。\n括弧内：条項を加える前の相手の基本受諾度（カーソルを合わせると詳細）。数値が分かり次第（最初の月から）、0未満の相手は除外されます。",
    "korean": "지금 제안할 수 있는 가장 수익성 높은 상품 양도 5건, 매달 재계산: 첫 주 가격으로 추정한 주간 이익, 상대가 완전히 수락하는 최적 수량 기준.\n이익이 나는 양도, 시장에 10 이상 잉여가 있는 상품, 전쟁 중이 아닌 상대만 표시합니다.\n괄호 안: 조항을 넣기 전 상대의 기본 수락도(마우스를 올리면 상세). 수치가 확인되면(첫 달부터) 0 미만인 상대는 제외됩니다.",
    "turkish": "Şu anda önerebileceğiniz en kârlı 5 mal transferi, her ay yeniden hesaplanır: ilk hafta fiyatlarıyla tahmin edilen haftalık kâr, ortağın tamamen kabul ettiği en iyi miktarda.\nYalnızca kârlı transferler, pazarınızda en az 10 fazlası olan mallar ve savaşta olmadığınız ortaklar.\nParantez içinde: ortağın herhangi bir madde öncesi temel kabulü (ayrıntı için üzerine gelin). 0'ın altındaki ortaklar, değerleri bilindiğinde (ilk aylarından itibaren) dışarıda bırakılır.",
}
S["ST_REC_REFRESH_TT"] = {
    "english": "Recompute the suggestions now.", "french": "Recalculer les suggestions maintenant.",
    "german": "Vorschläge jetzt neu berechnen.", "spanish": "Recalcular las sugerencias ahora.",
    "braz_por": "Recalcular as sugestões agora.", "polish": "Przelicz sugestie teraz.",
    "russian": "Пересчитать предложения сейчас.", "simp_chinese": "立即重新计算建议。",
    "japanese": "今すぐ提案を再計算します。", "korean": "지금 추천을 다시 계산합니다.",
    "turkish": "Önerileri şimdi yeniden hesapla.",
}
S["ST_REC_NONE"] = {
    "english": "No goods transfer would make a profit right now.",
    "french": "Aucun transfert de marchandises ne serait rentable pour l'instant.",
    "german": "Derzeit wäre keine Warenübereignung gewinnbringend.",
    "spanish": "Ahora mismo ninguna transferencia de bienes sería rentable.",
    "braz_por": "No momento nenhuma transferência de mercadorias seria lucrativa.",
    "polish": "Obecnie żaden transfer towarów nie byłby opłacalny.",
    "russian": "Сейчас ни одна передача товаров не принесла бы прибыли.",
    "simp_chinese": "目前没有任何商品输送能带来利润。",
    "japanese": "現在、利益が出る商品の譲渡はありません。",
    "korean": "현재 이익이 나는 상품 양도가 없습니다.",
    "turkish": "Şu anda hiçbir mal transferi kâr getirmez.",
}
# Shown until the first scan: a new game, or the mod just added to a save.
S["ST_REC_PENDING"] = {
    "english": "Computed when the month turns. Press the refresh button to compute now.",
    "french": "Calculé au changement de mois. Appuyez sur le bouton d'actualisation pour calculer maintenant.",
    "german": "Wird zum Monatswechsel berechnet. Drücken Sie die Aktualisieren-Schaltfläche, um jetzt zu berechnen.",
    "spanish": "Se calcula al cambiar de mes. Pulsa el botón de actualizar para calcularlo ahora.",
    "braz_por": "Calculado na virada do mês. Pressione o botão de atualizar para calcular agora.",
    "polish": "Obliczane na początku miesiąca. Naciśnij przycisk odświeżania, aby obliczyć teraz.",
    "russian": "Рассчитывается в начале месяца. Нажмите кнопку обновления, чтобы рассчитать сейчас.",
    "simp_chinese": "每月初计算。点击刷新按钮可立即计算。",
    "japanese": "月が変わると計算されます。今すぐ計算するには更新ボタンを押してください。",
    "korean": "달이 바뀔 때 계산됩니다. 지금 계산하려면 새로 고침 버튼을 누르세요.",
    "turkish": "Ay döndüğünde hesaplanır. Şimdi hesaplamak için yenile düğmesine basın.",
}
S["ST_REC_TREATY_TT"] = {
    "english": "Open a treaty with this country.", "french": "Ouvrir un traité avec ce pays.",
    "german": "Einen Vertrag mit diesem Land öffnen.", "spanish": "Abrir un tratado con este país.",
    "braz_por": "Abrir um tratado com este país.", "polish": "Otwórz traktat z tym krajem.",
    "russian": "Открыть договор с этой страной.", "simp_chinese": "与该国开启条约。",
    "japanese": "この国との条約を開きます。", "korean": "이 국가와 조약을 엽니다.",
    "turkish": "Bu ülkeyle bir antlaşma aç.",
}
# The partner's base acceptance in brackets after its name (st_rec_acc,
# evaluated from the partner's side through the row's Country datacontext),
# with an inline tooltip holding vanilla's own breakdown lines; the same
# #tooltippable form as the treasury line.
# The figure is the value the scan stored on the partner (st_rec_acc_scan, the
# same formula): a live ScriptValue here would rerun vanilla's acceptance
# formula per row on every frame. The breakdown runs only on hover.
_REC_ACC = ("#tooltippable #tooltip:[Country.GetTooltipTag],ST_REC_ACC_TT "
            "[Country.MakeScope.Var('st_rec_acc').GetValue|+=0]#!#!")
S["ST_REC_ACC_TT"] = {
    "english": "#header Base acceptance: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "french": "#header Acceptation de base: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "german": "#header Grundakzeptanz: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "spanish": "#header Aceptación base: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "braz_por": "#header Aceitação base: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "polish": "#header Akceptacja bazowa: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "russian": "#header Базовое одобрение: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "simp_chinese": "#header 基础接受度: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "japanese": "#header 基本受諾度: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "korean": "#header 기본 수락도: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
    "turkish": "#header Temel kabul: [Country.GetNameNoFormatting]#!\n[Country.MakeScope.GetScriptValueDesc('st_rec_acc')]",
}
# GetName draws the flag and the clickable name, as vanilla text does.
# Languages that would decline the name after "to" (Polish, Russian, Turkish)
# write "recipient: <name>"; Korean takes the particle as is.
_REC_ROW = {
    "english": "Send {Q} {G} to {C} ({A}): ~@money!{GAIN}/week",
    "french": "Envoyer {Q} {G} vers {C} ({A}) : ~@money!{GAIN}/semaine",
    "german": "{Q} {G} an {C} ({A}) senden: ~@money!{GAIN}/Woche",
    "spanish": "Enviar {Q} {G} a {C} ({A}): ~@money!{GAIN}/semana",
    "braz_por": "Enviar {Q} {G} para {C} ({A}): ~@money!{GAIN}/semana",
    "polish": "Wyślij {Q} {G}, odbiorca: {C} ({A}), ~@money!{GAIN}/tydz.",
    "russian": "Отправить {Q} {G}, получатель: {C} ({A}), ~@money!{GAIN}/нед.",
    "simp_chinese": "输送{Q}单位{G}至{C}（{A}）：约@money!{GAIN}/周",
    "japanese": "{Q}の{G}を{C}（{A}）へ送る：約@money!{GAIN}/週",
    "korean": "{C}({A})에 {Q} {G} 보내기: ~@money!{GAIN}/주",
    "turkish": "{Q} {G} gönder, alıcı: {C} ({A}), ~@money!{GAIN}/hafta",
}
# --- A good's own panel: its best partners (gen_st_recommender.py, gui_goods) ---
# The (ST) tag goes on the section header only (CLAUDE.md, tagging rule).
S["ST_REC_ONE_HEADER"] = {
    "english": "(ST) Best partners for this good", "french": "(ST) Meilleurs partenaires pour ce bien",
    "german": "(ST) Beste Partner für diese Ware", "spanish": "(ST) Mejores socios para este bien",
    "braz_por": "(ST) Melhores parceiros para este bem", "polish": "(ST) Najlepsi partnerzy dla tego towaru",
    "russian": "(ST) Лучшие партнёры для этого товара", "simp_chinese": "(ST) 此商品的最佳伙伴",
    "japanese": "(ST) この商品の最適な相手", "korean": "(ST) 이 상품의 최적 상대",
    "turkish": "(ST) Bu mal için en iyi ortaklar",
}
S["ST_REC_ONE_HEADER_TT"] = {
    "english": "The 3 most profitable countries to send this good to with a goods transfer, worked out when you open this panel: weekly profit from first-week prices, at the best quantity the partner fully accepts. In brackets: the partner's base acceptance before any article (hover for details); partners below 0 are left out.",
    "french": "Les 3 pays les plus rentables où envoyer ce bien par transfert de marchandises, calculés à l'ouverture de ce panneau : profit hebdomadaire aux prix de la première semaine, à la meilleure quantité que le partenaire accepte pleinement. Entre parenthèses : l'acceptation de base du partenaire avant tout article (survolez pour le détail) ; les partenaires sous 0 sont exclus.",
    "german": "Die 3 profitabelsten Länder, an die Sie diese Ware per Warenübereignung senden können, berechnet beim Öffnen dieses Fensters: wöchentlicher Gewinn zu den Preisen der ersten Woche, bei der besten Menge, die der Partner voll akzeptiert. In Klammern: die Grundakzeptanz des Partners vor jedem Artikel (Details beim Überfahren); Partner unter 0 werden ausgelassen.",
    "spanish": "Los 3 países más rentables a los que enviar este bien con una transferencia de bienes, calculados al abrir este panel: beneficio semanal con los precios de la primera semana, a la mejor cantidad que el socio acepta por completo. Entre paréntesis: la aceptación base del socio antes de cualquier artículo (pasa el cursor para el detalle); se omiten los socios por debajo de 0.",
    "braz_por": "Os 3 países mais lucrativos para enviar este bem com uma transferência de mercadorias, calculados ao abrir este painel: lucro semanal pelos preços da primeira semana, na melhor quantidade que o parceiro aceita totalmente. Entre parênteses: a aceitação base do parceiro antes de qualquer artigo (passe o cursor para detalhes); parceiros abaixo de 0 ficam de fora.",
    "polish": "3 najbardziej opłacalne kraje, do których można wysłać ten towar transferem towarów, obliczane przy otwarciu tego panelu: tygodniowy zysk po cenach z pierwszego tygodnia, przy najlepszej ilości, którą partner w pełni akceptuje. W nawiasie: bazowa akceptacja partnera przed jakimkolwiek artykułem (najedź, by zobaczyć szczegóły); partnerzy poniżej 0 są pomijani.",
    "russian": "3 самые выгодные страны для передачи этого товара, рассчитываются при открытии этой панели: недельная прибыль по ценам первой недели при лучшем объёме, который партнёр полностью принимает. В скобках: базовое одобрение партнёра до любых статей (наведите для подробностей); партнёры ниже 0 исключаются.",
    "simp_chinese": "通过商品输送发送此商品最赚钱的3个国家，在打开此面板时计算：按首周价格估算的每周利润，数量为对方完全接受的最优数量。括号内：在加入任何条款之前伙伴的基础接受度（悬停查看详情）；低于0的伙伴将被排除。",
    "japanese": "商品の譲渡でこの商品を送るのに最も利益の大きい3か国。このパネルを開いたときに計算：第1週の価格で推定した週利益、相手が完全に受け入れる最適な量。括弧内：条項を加える前の相手の基本受諾度（カーソルを合わせると詳細）。0未満の相手は除外されます。",
    "korean": "상품 양도로 이 상품을 보내기에 가장 수익성 높은 3개국, 이 패널을 열 때 계산: 첫 주 가격으로 추정한 주간 이익, 상대가 완전히 수락하는 최적 수량 기준. 괄호 안: 조항을 넣기 전 상대의 기본 수락도(마우스를 올리면 상세). 0 미만인 상대는 제외됩니다.",
    "turkish": "Bu malı mal transferiyle göndermek için en kârlı 3 ülke, bu panel açıldığında hesaplanır: ilk hafta fiyatlarıyla haftalık kâr, ortağın tamamen kabul ettiği en iyi miktarda. Parantez içinde: ortağın herhangi bir madde öncesi temel kabulü (ayrıntı için üzerine gelin); 0'ın altındaki ortaklar dışarıda bırakılır.",
}
S["ST_REC_ONE_PENDING"] = {
    "english": "Looking for partners...", "french": "Recherche de partenaires...",
    "german": "Suche nach Partnern...", "spanish": "Buscando socios...",
    "braz_por": "Procurando parceiros...", "polish": "Szukanie partnerów...",
    "russian": "Поиск партнёров...", "simp_chinese": "正在寻找伙伴...",
    "japanese": "相手を探しています...", "korean": "상대를 찾는 중...",
    "turkish": "Ortak aranıyor...",
}
S["ST_REC_ONE_NONE"] = {
    "english": "No partner would pay for this good right now. A goods transfer needs 10 or more spare in your market.",
    "french": "Aucun partenaire ne paierait ce bien pour l'instant. Un transfert de marchandises demande au moins 10 en surplus sur votre marché.",
    "german": "Derzeit würde kein Partner für diese Ware zahlen. Eine Warenübereignung braucht mindestens 10 Überschuss in Ihrem Markt.",
    "spanish": "Ahora mismo ningún socio pagaría por este bien. Una transferencia de bienes necesita al menos 10 de sobra en tu mercado.",
    "braz_por": "No momento nenhum parceiro pagaria por este bem. Uma transferência de mercadorias precisa de pelo menos 10 de sobra no seu mercado.",
    "polish": "Obecnie żaden partner nie zapłaciłby za ten towar. Transfer towarów wymaga co najmniej 10 nadwyżki na twoim rynku.",
    "russian": "Сейчас ни один партнёр не заплатил бы за этот товар. Для передачи товаров нужно не меньше 10 в избытке на вашем рынке.",
    "simp_chinese": "目前没有伙伴愿意为此商品付款。商品输送需要你的市场有至少10单位盈余。",
    "japanese": "現在、この商品に支払う相手はいません。商品の譲渡には自国市場に10以上の余剰が必要です。",
    "korean": "현재 이 상품에 값을 치를 상대가 없습니다. 상품 양도에는 시장에 10 이상의 잉여가 필요합니다.",
    "turkish": "Şu anda hiçbir ortak bu mal için ödeme yapmaz. Mal transferi için pazarınızda en az 10 fazla gerekir.",
}
for _n in range(1, 4):
    _p = "GetPlayer.MakeScope.Var('st_rec_x{}%d')" % _n
    S[f"ST_REC_ONE_ROW_{_n}"] = {
        _l: _t.format(Q="[" + _p.format("q") + ".GetValue|0]",
                      G="[GetPlayer.MakeScope.Var('st_rec_xk').GetGoods.GetName]",
                      C="[" + _p.format("c") + ".GetCountry.GetName]",
                      GAIN="[" + _p.format("g") + ".GetValue|0]",
                      A=_REC_ACC)
        for _l, _t in _REC_ROW.items()}
for _n in range(1, 6):
    _p = "GetPlayer.MakeScope.Var('st_rec_{}%d')" % _n
    S[f"ST_REC_ROW_{_n}"] = {
        _l: _t.format(Q="[" + _p.format("q") + ".GetValue|0]",
                      G="[" + _p.format("k") + ".GetGoods.GetName]",
                      C="[" + _p.format("c") + ".GetCountry.GetName]",
                      GAIN="[" + _p.format("g") + ".GetValue|0]",
                      A=_REC_ACC)
        for _l, _t in _REC_ROW.items()}

# The card's thumb (tools/st_happy.py): the most acceptance this good can buy
# and the smallest quantity for it. "acceptance" is vanilla's own word in
# TREATY_DRAFT_ACCEPTANCE_WITH_LABEL_GOODS, the line this one replaces.
_HAPPY = {
    "english": "Up to {P} acceptance, from {Q} a week",
    "french": "Jusqu'à {P} d'acceptation, dès {Q} par semaine",
    "german": "Bis zu {P} Akzeptanz, ab {Q} pro Woche",
    "spanish": "Hasta {P} de aceptación, desde {Q} por semana",
    "braz_por": "Até {P} de aceitação, a partir de {Q} por semana",
    "polish": "Do {P} pkt akceptacji, od {Q} na tydzień",
    "russian": "До {P} согласия, от {Q} в неделю",
    "simp_chinese": "接受度最高{P}，每周{Q}起",
    "japanese": "受諾 最大{P}、週{Q}から",
    "korean": "수용도 최대 {P}, 주당 {Q}부터",
    "turkish": "En fazla {P} kabul, haftada {Q} birimden itibaren",
}
for _k, _q in (("SEND", "@@HAPPY_Q_SEND@@"), ("RECV", "@@HAPPY_Q_RECV@@")):
    S[f"ST_C_HAPPY_{_k}"] = {_l: _t.format(P="@@HAPPY_TEXT@@", Q=f"[{_q}|0]") for _l, _t in _HAPPY.items()}
# Who can send us a good we are short of (gen_st_recommender.py, st_rec_try_import).
_IMP_ROW = {
    "english": "Get {Q} {G} from {C} ({A}): {P} acceptance",
    "french": "Obtenir {Q} {G} de {C} ({A}) : {P} d'acceptation",
    "german": "{Q} {G} von {C} ({A}) erhalten: {P} Akzeptanz",
    "spanish": "Obtener {Q} {G} de {C} ({A}): {P} de aceptación",
    "braz_por": "Obter {Q} {G} de {C} ({A}): {P} de aceitação",
    "polish": "Otrzymaj {Q} {G}, nadawca: {C} ({A}), {P} pkt akceptacji",
    "russian": "Получить {Q} {G}, отправитель: {C} ({A}), {P} согласия",
    "simp_chinese": "从{C}（{A}）获得{Q}单位{G}：{P}接受度",
    "japanese": "{C}（{A}）から{Q}の{G}を得る：{P} 受諾",
    "korean": "{C}({A})에서 {Q} {G} 받기: {P} 수용도",
    "turkish": "{Q} {G} al, gönderen: {C} ({A}), {P} kabul",
}
for _n in range(1, 4):
    _p = "GetPlayer.MakeScope.Var('st_rec_i{}%d')" % _n
    S[f"ST_REC_IMP_ROW_{_n}"] = {
        _l: _t.format(Q="[" + _p.format("q") + ".GetValue|0]",
                      G="[GetPlayer.MakeScope.Var('st_rec_xk').GetGoods.GetName]",
                      C="[" + _p.format("c") + ".GetCountry.GetName]",
                      P="[" + _p.format("p") + ".GetValue|+=0]",
                      A=_REC_ACC)
        for _l, _t in _IMP_ROW.items()}
S["ST_REC_IMP_NONE"] = {
    "english": "You are short of this good, and no country would send it to you right now.",
    "french": "Vous manquez de ce bien, et aucun pays ne vous en enverrait pour l'instant.",
    "german": "Ihnen fehlt diese Ware, und derzeit würde kein Land sie Ihnen senden.",
    "spanish": "Te falta este bien y ahora mismo ningún país te lo enviaría.",
    "braz_por": "Este bem está em falta no seu mercado e no momento nenhum país o enviaria.",
    "polish": "Brakuje ci tego towaru i obecnie żaden kraj by ci go nie wysłał.",
    "russian": "Вам не хватает этого товара, и сейчас ни одна страна его вам не отправит.",
    "simp_chinese": "你缺少此商品，目前没有国家愿意向你输送。",
    "japanese": "この商品は不足していますが、現在送ってくれる国はありません。",
    "korean": "이 상품이 부족하지만, 현재 보내 줄 국가가 없습니다.",
    "turkish": "Bu mal sizde eksik ve şu anda hiçbir ülke size göndermez.",
}
_IMP_TT = {
    "english": " When you are short of the good: the 3 countries that would send you the most, with the acceptance it adds.",
    "french": " Si ce bien vous manque : les 3 pays qui vous en enverraient le plus, avec l'acceptation que cela ajoute.",
    "german": " Wenn Ihnen die Ware fehlt: die 3 Länder, die Ihnen am meisten senden würden, mit der zusätzlichen Akzeptanz.",
    "spanish": " Si te falta el bien: los 3 países que más te enviarían, con la aceptación que suma.",
    "braz_por": " Se o bem estiver em falta: os 3 países que mais enviariam, com a aceitação que isso soma.",
    "polish": " Gdy brakuje ci towaru: 3 kraje, które wysłałyby ci go najwięcej, z akceptacją, jaką to daje.",
    "russian": " Если товара не хватает: 3 страны, которые отправили бы больше всего, и согласие, которое это добавит.",
    "simp_chinese": "当你缺少此商品时：能向你输送最多的3个国家，以及由此增加的接受度。",
    "japanese": "この商品が不足しているとき：最も多く送ってくれる3か国と、それで増える受諾。",
    "korean": " 이 상품이 부족할 때: 가장 많이 보내 줄 3개국과 그로 인해 늘어나는 수용도.",
    "turkish": " Bu mal sizde eksikse: en çok gönderecek 3 ülke ve bunun eklediği kabul.",
}
for _l, _t in _IMP_TT.items():
    S["ST_REC_ONE_HEADER_TT"][_l] += _t

# The treasury line's own label, prepended to vanilla's expenses headers.
NET_TREATY_INCOME = {
    "english": "(ST) Net treaty income:", "french": "(ST) Revenu net des traités :",
    "german": "(ST) Nettoeinnahmen aus Verträgen:", "spanish": "(ST) Ingreso neto de tratados:",
    "braz_por": "(ST) Receita líquida de tratados:", "polish": "(ST) Dochód netto z traktatów:",
    "russian": "(ST) Чистый доход по договорам:", "simp_chinese": "(ST) 条约净收入：",
    "japanese": "(ST) 条約の純収入：", "korean": "(ST) 조약 순수입:", "turkish": "(ST) Net antlaşma geliri:",
}

# A renegotiation draft: what the treaty being renegotiated sends of this good
# today (QA). First line of the draft tooltip's renegotiation group; also the
# run's check that the amended treaty is read at all (2026-12-02).
_QA = "[@@QA_D@@|0]"
S["ST_D_RENEG_NOW_R"] = {
    "english": f"This treaty sends {_QA} a week today.",
    "french": f"Ce traité envoie aujourd'hui {_QA} par semaine.",
    "german": f"Dieser Vertrag sendet derzeit {_QA} pro Woche.",
    "spanish": f"Este tratado envía hoy {_QA} por semana.",
    "braz_por": f"Este tratado envia hoje {_QA} por semana.",
    "polish": f"Ten traktat wysyła obecnie {_QA} na tydzień.",
    "russian": f"Сейчас этот договор отправляет {_QA} в неделю.",
    "simp_chinese": f"该条约目前每周输送{_QA}。",
    "japanese": f"この条約は現在、週{_QA}を送っています。",
    "korean": f"이 조약은 현재 주당 {_QA}을(를) 보냅니다.",
    "turkish": f"Bu antlaşma şu anda haftada {_QA} gönderiyor.",
}
# A renegotiation draft's lines (gen_smart_trade_gui DR, 2026-12-02): the
# same words, the draft market's figures swapped for the renegotiation ones
# (the article replaces what the amended treaty sends; "already sent" is
# then what OTHER treaties send).
_R_TOKENS = {"@@D_PP1@@": "@@R_PP1@@", "@@D_PH1@@": "@@R_PH1@@", "@@D_MARGIN@@": "@@R_MARGIN@@",
             "@@D_NET_MID@@": "@@R_NET_MID@@", "@@D_NET_LAND@@": "@@R_NET_LAND@@",
             "@@D_STACK@@": "@@R_STACK@@", "@@Q0_D@@": "@@Q0R_D@@", "@@D_CROSS@@": "@@R_CROSS@@"}
for _k in ("ST_D_MARGIN", "ST_D_STACK", "ST_D_CROSS", "ST_D_NET_LAND", "ST_D_NET_SEA", "ST_ROW_D_LAND", "ST_ROW_D_SEA"):
    S[_k + "_R"] = {}
    for _l, _t in S[_k].items():
        for _a, _b in _R_TOKENS.items():
            _t = _t.replace(_a, _b)
        assert _t != S[_k][_l] and not any(_a in _t for _a in _R_TOKENS), (_k, _l)
        S[_k + "_R"][_l] = _t

for _k, _v in S.items():
    assert set(_v) == set(LANGS), (_k, set(LANGS) ^ set(_v))
assert set(NET_TREATY_INCOME) == set(LANGS)
