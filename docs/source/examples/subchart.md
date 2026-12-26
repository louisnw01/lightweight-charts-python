# Subcharts

## Grid of 4

```python
import pandas as pd
from lightweight_charts import Chart

if __name__ == '__main__':
    chart = Chart(inner_width=0.5, inner_height=0.5)
    chart2 = chart.create_subchart(position='right', width=0.5, height=0.5)
    chart3 = chart.create_subchart(position='left', width=0.5, height=0.5)
    chart4 = chart.create_subchart(position='right', width=0.5, height=0.5)

    chart.watermark('1')
    chart2.watermark('2')
    chart3.watermark('3')
    chart4.watermark('4')

    df = pd.read_csv('ohlcv.csv')
    chart.set(df)
    chart2.set(df)
    chart3.set(df)
    chart4.set(df)

    chart.show(block=True)

```
___

## Synced Line Chart

```python
import pandas as pd
from lightweight_charts import Chart

if __name__ == '__main__':
    chart = Chart(inner_width=1, inner_height=0.8)
    chart.time_scale(visible=False)

    chart2 = chart.create_subchart(width=1, height=0.2, sync=True)
    line = chart2.create_line()
    
    df = pd.read_csv('ohlcv.csv')
    df2 = pd.read_csv('rsi.csv')

    chart.set(df)
    line.set(df2)

    chart.show(block=True)
```
___

## Trend line on an indicator subchart

Draw on the indicator series returned by `create_line()`, not on the
subchart object. A drawing belongs to the series it is attached to, so
`indicator.trend_line(...)` uses the indicator's scale rather than the
subchart's candlestick series.

This notebook example uses synthetic values so it runs without a CSV:

```python
import pandas as pd
from lightweight_charts import JupyterChart

times = pd.date_range('2025-01-06', periods=4, freq='D')
prices = pd.DataFrame({
    'time': times,
    'open': [100, 102, 101, 104],
    'high': [103, 104, 105, 106],
    'low': [99, 100, 100, 103],
    'close': [102, 101, 104, 105],
})
signal = pd.DataFrame({'time': times, 'signal': [35, 47, 42, 58]})

chart = JupyterChart(height=450, inner_width=1, inner_height=0.7)
panel = chart.create_subchart(width=1, height=0.3, sync=True)
indicator = panel.create_line('signal')
chart.set(prices)
indicator.set(signal)

indicator.trend_line(
    start_time=times[0], start_value=35,
    end_time=times[-1], end_value=58,
    line_color='#FFA500', width=2, style='dashed',
)

chart.load()
```

___

## Grid of 4 with maximize buttons

```python
import pandas as pd
from lightweight_charts import Chart

# ascii symbols
FULLSCREEN = '■'
CLOSE = '×'


def on_max(target_chart):
    button = target_chart.topbar['max']
    if button.value == CLOSE:
        [c.resize(0.5, 0.5) for c in charts]
        button.set(FULLSCREEN)
    else:
        for chart in charts:
            width, height = (1, 1) if chart == target_chart else (0, 0)
            chart.resize(width, height)
        button.set(CLOSE)


if __name__ == '__main__':
    main_chart = Chart(inner_width=0.5, inner_height=0.5)
    charts = [
        main_chart,
        main_chart.create_subchart(position='top', width=0.5, height=0.5),
        main_chart.create_subchart(position='left', width=0.5, height=0.5),
        main_chart.create_subchart(position='right', width=0.5, height=0.5),
    ]

    df = pd.read_csv('examples/1_setting_data/ohlcv.csv')
    for i, c in enumerate(charts):
        chart_number = str(i+1)
        c.watermark(chart_number)
        c.topbar.textbox('number', chart_number)
        c.topbar.button('max', FULLSCREEN, False, align='right', func=on_max)
        c.set(df)

    charts[0].show(block=True)
```
