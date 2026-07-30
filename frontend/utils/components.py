# utils/components.py
# Small reusable UI pieces shared across the admin CRUD tabs.

import pandas as pd
import streamlit as st


def show_table(records, empty_message="No records found."):
    """Render a list of dicts as a Streamlit dataframe."""
    if not records:
        st.info(empty_message)
        return None
    df = pd.DataFrame(records)
    st.dataframe(df, width="stretch", hide_index=True)
    return df


def id_selectbox(label, records, id_field, label_fields=None, key=None, label_fn=None):
    """
    Build a selectbox from a list of dict records.
    label_fields: list of dict keys to join for the display label (ignored if label_fn is given).
    label_fn: optional function(record) -> str for full control over the label.
    `key` MUST be unique across the whole app (Streamlit tabs all execute on
    every rerun, so two selectboxes with the same default key - e.g. two
    "Student" pickers in different tabs - collide). Defaults to a key built
    from label + id_field, but pass an explicit key when reusing the same
    label in more than one place.
    Returns the selected record's id, or None.
    """
    if not records:
        st.info(f"No {label.lower()} available yet.")
        return None

    if label_fn is not None:
        options = {rec[id_field]: label_fn(rec) for rec in records}
    else:
        options = {
            rec[id_field]: " - ".join(str(rec.get(f, "")) for f in (label_fields or []))
            for rec in records
        }
    widget_key = key or f"select_{label}_{id_field}"
    selected_label = st.selectbox(
        label, options=list(options.values()), key=widget_key
    )
    for _id, lbl in options.items():
        if lbl == selected_label:
            return _id
    return None
