"""Данные из Spark UI: список заданий, таблица стадий и граф DAG Visualization."""
import html
import json
import os
import re
import time
import urllib.request

import graphviz
import pandas as pd
from IPython.display import Image, display


def _api(spark, path):
    time.sleep(1)      # интерфейс обновляется с небольшой задержкой
    sc = spark.sparkContext
    return json.load(urllib.request.urlopen(f'{sc.uiWebUrl}/api/v1/applications/{sc.applicationId}{path}'))


def jobs(spark):
    return sorted(_api(spark, '/jobs'), key=lambda j: j['jobId'])


def stages(spark):
    cols = ['stageId', 'status', 'numTasks', 'inputBytes', 'shuffleWriteRecords', 'shuffleReadRecords']
    return pd.DataFrame(_api(spark, '/stages')).sort_values('stageId')[cols].reset_index(drop=True)


def show_dag(spark, job_id):
    """Берёт описание графа со страницы задания в Spark UI и рисует его через Graphviz."""
    page = urllib.request.urlopen(f'{spark.sparkContext.uiWebUrl}/jobs/job/?id={job_id}').read().decode()
    body = []
    for block in page.split('<div class="stage-metadata"')[1:]:
        dot = html.unescape(re.search(r'<div class="dot-file">(.*?)</div>', block, re.S).group(1))
        dot = dot[dot.index('\n') + 1:dot.rindex('}')]
        dot = re.sub(r'^\s*id="graph_\d+";\n', '', dot)
        dot = dot.replace('subgraph graph_stage_', 'subgraph cluster_stage_')     # рамка вокруг стадии
        dot = re.sub(r'label="\*\(1\) Generate.*?\[(\d+)\] \[Cached\].*?"',        # подпись кэша - целый план, сокращаю
                     r'label="Generate posexplode + LocalTableScan [\1]\\n[Cached]" style=filled fillcolor="#a8e6a1"', dot)
        dot = re.sub(r'<br>[^"]*', '', dot)
        body.append(dot)
        for a, b in re.findall(r'<div class="incoming-edge">(\d+),(\d+)</div>', block):
            body.append(f'{a} -> {b} [color="#c0392b" penwidth=2 label=" shuffle" fontcolor="#c0392b"];')
    head = (f'digraph G {{ label="Job {job_id}"; labelloc=t; fontsize=18; fontname="DejaVu Sans"; '
            'node [shape=box fontsize=11 fontname="DejaVu Sans"]; edge [arrowsize=0.7];\n')
    os.makedirs('img', exist_ok=True)
    src = graphviz.Source(head + '\n'.join(body) + '\n}', format='png')
    display(Image(src.render(f'img/dag_job{job_id}', cleanup=True)))
