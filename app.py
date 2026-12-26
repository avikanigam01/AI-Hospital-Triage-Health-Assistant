"""Educational UI. Never load untrusted joblib artifacts."""
from math import isfinite

import streamlit as st
from components.sidebar import show_sidebar


def assess(data, predictor=None):
    """Validate the widget contract before importing artifact-dependent code."""
    for name, low, high in [('age', 0, 120), ('temperature', 34, 42),
                            ('heart_rate', 40, 180), ('pain', 0, 10), ('days', 1, 30)]:
        value = data.get(name)
        if (type(value) not in (int, float) or not isfinite(value)
                or not low <= value <= high or (name != 'temperature' and type(value) != int)):
            raise ValueError(name)
    symptom = data.get('symptom')
    if not isinstance(symptom, str) or not symptom.strip():
        raise ValueError('symptom')
    if predictor is None:
        from backend.predictor import predict as predictor
    result = predictor(data['age'], data['temperature'], data['heart_rate'],
                       data['pain'], symptom.strip(), data['days'])
    if not isinstance(result, dict) or any(not isinstance(result.get(k), str)
            or not result[k].strip() for k in ['risk', 'department']):
        raise RuntimeError('Invalid labels')
    score = float(result['confidence'])
    if not 0 <= score <= 100:
        raise RuntimeError('Invalid score')
    return result['risk'], result['department'], score


def main():
    st.set_page_config(page_title='Triage lab', page_icon='🔬', layout='wide',
                       initial_sidebar_state='expanded')
    data = show_sidebar()
    st.caption('TEAM PHOENIX   /   MACHINE LEARNING LAB')
    st.title('Hospital triage explorer')
    st.warning('Educational prototype only. Use fictional examples. Never use the output for care decisions.')
    demo, guide = st.tabs(['Explore a case', 'How it works'])
    with demo:
        with st.container(border=True):
            st.subheader('Case preview')
            st.write(f"{data['symptom']} · {data['days']} day(s) · Age {data['age']}")
            a, b, c = st.columns(3)
            a.metric('Temperature', f"{data['temperature']:.1f} °C")
            b.metric('Heart rate', f"{data['heart_rate']} bpm")
            c.metric('Pain input', f"{data['pain']} / 10")
        if not data['predict']:
            st.info('Choose fictional inputs in the sidebar and run the example. Changing any input clears the result.')
        else:
            try:
                risk, department, score = assess(data)
            except ValueError:
                st.error('Check the inputs and symptom vocabulary. No result is available.')
            except Exception:
                st.error('Model resources are unavailable or incompatible. No result was generated.')
            else:
                st.subheader('Model output')
                a, b = st.columns(2)
                a.metric('Triage label', risk)
                b.metric('Department label', department)
                st.progress(score / 100, text=f'Top triage class score · {score:.1f}%')
                st.caption('This score describes the classifier output. It does not measure clinical certainty or severity.')
                with st.expander('Inspect the original demonstration rules'):
                    from backend.recommendation import get_recommendation
                    st.caption('Illustrative lookup text only. These rules are separate from model training.')
                    try:
                        rules = get_recommendation(dict(risk=risk, department=department, confidence=score))
                        st.text(rules['seek_care'])
                        for item in rules['first_aid']:
                            st.text(item)
                    except (KeyError, TypeError, ValueError):
                        st.info('No example rule matches this label.')
    with guide:
        st.subheader('Six inputs, two classifiers')
        st.write('Age, temperature, heart rate, pain, encoded symptom and duration feed separate random forests. Gender is unused.')
        st.write('A class score alone cannot explain which feature drove a decision. The synthetic CI benchmark checks software behaviour only. Patient-level generalisation and calibration remain unknown.')
        st.caption('Only load trusted artifacts from the reviewed training pipeline. Never upload patient records.')


if __name__ == '__main__':
    main()
