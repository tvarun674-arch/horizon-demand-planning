import os, json, sqlite3, zipfile
from pathlib import Path
import pandas as pd
import numpy as np

root = Path(os.getenv("DATA_DIR", "."))
db = sqlite3.connect("work.sqlite")


def save(df, name):
    df.to_sql(name, db, index=False, if_exists="replace", chunksize=5000)


def sql(query):
    return pd.read_sql_query(query, db)


def publish(frame):
    assert len(frame) and not frame.isna().any().any()
    save(frame, "report")
    Path("report.tmp").write_text(frame.to_json(orient="records", double_precision=3))
    Path("report.tmp").replace("report.json")
    print(frame.shape, frame.head(2))


with zipfile.ZipFile(root / "m5.zip") as z:
    raw = pd.read_csv(z.open("sales_train_evaluation.csv"))
days = raw.filter(regex="^d_")

# Walk forward one day at a time. No target observation enters its own forecast.
group = days.groupby(raw.dept_id).sum().T
forecast = sum(group.shift(7 * k) for k in range(1, 5)) / 4
out = []
for dept in group:
    for d in group.index[-56:]:
        out.append(
            [
                dept,
                int(d[2:]),
                group.at[d, dept],
                forecast.at[d, dept],
                group.shift(7).at[d, dept],
            ]
        )
save(pd.DataFrame(out, columns="dept day actual forecast naive".split()), "holdout")
publish(sql("select *,abs(actual-forecast) error from holdout order by dept,day"))
