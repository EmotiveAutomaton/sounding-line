# FAD3. A named event, months later (the analyst's)

- **Source.** The Worry Waves third wave: up to two life events a person, each with a month, a year and an impact.
- **Ask.** `runners/drive/cards/week8_cluster_ols.py`, across people: her wave-three sadness, anxiety and happiness on the size of her most recent event's impact, the months since it, and their product, for bad events (impact under zero) and good events apart, with her wave-two rating of the same feeling held.
- **Guess (the curator's two rates, at the scale of months).** A bad event still shows after more months than a good one: the product term is nearer zero for bad events.
- **Limit sentence.** People chose which events to name and rated their impact at the same sitting. This is one wave and a comparison between people.
- **What changes in the engine.** A description for the note beside E11, at a scale the diaries do not reach.

## December 3 source check

The original CSV header matched the archive receipt (`2bcf5ee582fb0203628ad72f266d0e5a482f4a3965d36446a39734cac7d0155e`). The provider codebook matched SHA-256 `903e049f04a06c8296117937b4a94713f9a1ee77619d90a820534eaad5c981ee`. Rows 92–101 of its first sheet identify two Wave 3 events. Each has a presence flag, year, month and impact. All eight wave-suffixed headers occur exactly once. Use `life_event_binary_wave3`, `life_event_date_year_wave3`, `life_event_date_month_wave3` and `life_event_impact_wave3` for the first event. The second fields insert `_2` immediately before `_wave3`. Impact ranges from −10 to +10. Sadness, anxiety and happiness each use a 1-to-9 scale and each has separate `_wave2` and `_wave3` columns. The final survey took place in April 2022. [Provider codebook](https://osf.io/sdp8n/) · [Study methods](https://doi.org/10.1038/s41597-023-02438-y)

The remaining dependency is a provider rule for repeated platform identifiers. FAD3 uses the same person's Wave 2 rating as a control and resamples people. The wide file supplies wave-specific columns, but its documentation leaves the treatment of multiple records sharing a platform identifier unresolved. The check covered the header and codebook only. The archive's field receipt is `DC-20261203-SOURCE-KEY-STATUS/WORRY_WAVES_EVENT_FIELDS.json`, SHA-256 `98909b03bffce1aa1eddc28a3cf61654700cab3e11cb547824719eff34ac4f59`.
