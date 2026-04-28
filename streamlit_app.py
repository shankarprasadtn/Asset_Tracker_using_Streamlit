
import streamlit as st
import pandas as pd
import qrcode
from pathlib import Path
from io import BytesIO
st.set_page_config(page_title='Asset QR Tracker', layout='wide')
DATA='asset_data.xlsx'
QR_DIR=Path('qr_images'); QR_DIR.mkdir(exist_ok=True)
st.title('Asset QR Tracker')
if 'logged_in' not in st.session_state: st.session_state.logged_in=False
if not st.session_state.logged_in:
    u=st.text_input('Username'); p=st.text_input('Password', type='password')
    if st.button('Login'):
        if u=='admin' and p=='Admin@123':
            st.session_state.logged_in=True; st.rerun()
        else: st.error('Invalid credentials')
else:
    if st.button('Logout'): st.session_state.logged_in=False; st.rerun()
    t1,t2,t3=st.tabs(['Add Asset','Search','All Assets'])
    with t1:
        name=st.text_input('Asset Name'); tag=st.text_input('Asset Tag')
        user=st.text_input('Assigned User'); location=st.text_input('Location')
        if st.button('Generate & Save'):
            rec=pd.DataFrame([[name,tag,user,location]],columns=['Asset Name','Asset Tag','User','Location'])
            if Path(DATA).exists(): rec=pd.concat([pd.read_excel(DATA),rec],ignore_index=True)
            rec.to_excel(DATA,index=False)
            img=qrcode.make(f'{name}|{tag}|{user}|{location}'); file=QR_DIR/f'{tag}.png'; img.save(file)
            st.success('Saved'); st.image(str(file),width=200)
    with t2:
        s=st.text_input('Search')
        if Path(DATA).exists() and s:
            df=pd.read_excel(DATA)
            f=df[df.astype(str).apply(lambda x:x.str.contains(s,case=False)).any(axis=1)]
            st.dataframe(f,use_container_width=True)
    with t3:
        if Path(DATA).exists():
            df=pd.read_excel(DATA); st.dataframe(df,use_container_width=True)
            bio=BytesIO(); df.to_excel(bio,index=False)
            st.download_button('Download Excel',bio.getvalue(),'asset_export.xlsx')
