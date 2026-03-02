"""
DUN-14 Code Generator - Streamlit Application

A modern, professional web application for generating DUN-14 (GTIN-14) codes
from EAN-13 universal product codes for Mercado Libre packaging.
"""

import streamlit as st
import barcode
from barcode.writer import ImageWriter
from io import BytesIO
from PIL import Image, ImageDraw
from dun14_generator import generate_dun14, validate_ean13, format_dun14_breakdown


def add_itf14_bearer_bars(barcode_image, border_width=10):
    """
    Add the characteristic black border (bearer bars) to ITF-14 barcode.
    Bearer bars are the thick black frames around ITF-14 barcodes.
    
    Args:
        barcode_image: PIL Image of the barcode
        border_width: Width of the bearer bars in pixels
        
    Returns:
        PIL Image with bearer bars added
    """
    # Create a new image with extra space for the border
    width, height = barcode_image.size
    new_width = width + (border_width * 2)
    new_height = height + (border_width * 2)
    
    # Create white background
    bordered_image = Image.new('RGB', (new_width, new_height), 'white')
    
    # Paste original barcode in the center
    bordered_image.paste(barcode_image, (border_width, border_width))
    
    # Draw the bearer bars (black border)
    draw = ImageDraw.Draw(bordered_image)
    
    # Top bearer bar
    draw.rectangle(
        [(0, 0), (new_width, border_width)],
        fill='black'
    )
    
    # Bottom bearer bar
    draw.rectangle(
        [(0, new_height - border_width), (new_width, new_height)],
        fill='black'
    )
    
    # Left bearer bar
    draw.rectangle(
        [(0, 0), (border_width, new_height)],
        fill='black'
    )
    
    # Right bearer bar
    draw.rectangle(
        [(new_width - border_width, 0), (new_width, new_height)],
        fill='black'
    )
    
    return bordered_image


# Page configuration
st.set_page_config(
    page_title="Generador DUN-14 | Mercado Libre",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for professional design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    /* Main background */
    .main {
        background: linear-gradient(to bottom, #f8f9fa 0%, #e9ecef 100%);
        padding: 2rem 4rem;
        max-width: 1400px;
        margin: 0 auto;
    }
    
    .stApp {
        background: transparent;
    }
    
    /* Header styling */
    .app-header {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        color: white;
        padding: 2.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
        text-align: center;
    }
    
    .app-header h1 {
        color: white;
        font-weight: 700;
        font-size: 2.2rem;
        margin: 0 0 0.5rem 0;
        letter-spacing: -0.5px;
    }
    
    .app-header p {
        color: #ecf0f1;
        font-size: 1rem;
        margin: 0;
        opacity: 0.95;
    }
    
    /* Card containers */
    .card {
        background: white;
        border-radius: 12px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        border: 1px solid #e9ecef;
    }
    
    /* Section headers */
    h3 {
        color: #2c3e50;
        font-weight: 600;
        font-size: 1.3rem;
        margin-bottom: 1.5rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #3498db;
    }
    
    /* Input styling */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select {
        border-radius: 8px;
        border: 2px solid #dee2e6;
        padding: 0.75rem;
        font-size: 1rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus {
        border-color: #3498db;
        box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.85rem 2.5rem;
        font-weight: 600;
        font-size: 1.05rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(52, 152, 219, 0.3);
        width: 100%;
        margin-top: 1rem;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(52, 152, 219, 0.4);
        background: linear-gradient(135deg, #2980b9 0%, #21618c 100%);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* Download button */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #27ae60 0%, #229954 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.7rem 1.5rem;
        font-weight: 500;
        font-size: 0.95rem;
        transition: all 0.3s ease;
        box-shadow: 0 3px 10px rgba(39, 174, 96, 0.3);
        width: 100%;
    }
    
    .stDownloadButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 5px 15px rgba(39, 174, 96, 0.4);
    }
    
    /* Copy button styling */
    button[kind="secondary"] {
        background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.7rem 1.5rem !important;
        font-weight: 500 !important;
        font-size: 0.95rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 3px 10px rgba(243, 156, 18, 0.3) !important;
    }
    
    button[kind="secondary"]:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 5px 15px rgba(243, 156, 18, 0.4) !important;
        background: linear-gradient(135deg, #e67e22 0%, #d35400 100%) !important;
    }
    
    /* Result display */
    .result-container {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        color: white;
        border-radius: 12px;
        padding: 2.5rem;
        margin: 2rem 0;
        text-align: center;
        box-shadow: 0 8px 25px rgba(44, 62, 80, 0.3);
        animation: fadeIn 0.5s ease;
    }
    
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: scale(0.95);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    .result-label {
        font-size: 0.9rem;
        opacity: 0.9;
        margin-bottom: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .dun14-display {
        font-size: 3.2rem;
        font-weight: 700;
        letter-spacing: 0.15em;
        margin: 1rem 0;
        font-family: 'Courier New', monospace;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
    }
    
    .result-breakdown {
        font-size: 0.95rem;
        opacity: 0.85;
        margin-top: 1rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    /* Barcode container */
    .barcode-section {
        background: white;
        border-radius: 12px;
        padding: 2rem;
        margin: 2rem 0;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
        border: 2px solid #e9ecef;
    }
    
    /* Metrics styling */
    .stMetric {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #3498db;
    }
    
    .stMetric label {
        color: #6c757d;
        font-size: 0.85rem;
        font-weight: 500;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        color: #2c3e50;
        font-size: 1.5rem;
        font-weight: 600;
    }
    
    /* Info boxes */
    .stAlert {
        border-radius: 10px;
        border-left: 4px solid #3498db;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #6c757d;
        font-size: 0.85rem;
        padding: 2rem 0 1rem 0;
        margin-top: 3rem;
        border-top: 1px solid #dee2e6;
    }
    
    /* Divider */
    hr {
        border: none;
        border-top: 1px solid #dee2e6;
        margin: 2rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class='app-header'>
    <h1>📦 Generador de Códigos DUN-14</h1>
    <p>Sistema profesional para generar códigos GTIN-14 para empaques de Mercado Libre</p>
</div>
""", unsafe_allow_html=True)

# Initialize session state
if 'generated_dun14' not in st.session_state:
    st.session_state.generated_dun14 = None
if 'ean13_input' not in st.session_state:
    st.session_state.ean13_input = ""

# Main input section
st.markdown("### 🔢 Datos del Producto")

col1, col2 = st.columns([2, 1])

with col1:
    ean13 = st.text_input(
        "Código EAN-13 (13 dígitos)",
        value=st.session_state.ean13_input,
        max_chars=13,
        placeholder="0704537460138",
        help="Ingresa el código universal de 13 dígitos de tu producto"
    )

with col2:
    pieces = st.number_input(
        "Número de piezas",
        min_value=1,
        value=1,
        help="Cantidad de unidades en el empaque (solo informativo)"
    )

# Packaging level selector
packaging_level = st.selectbox(
    "Nivel de empaque",
    options=list(range(1, 9)),
    index=0,
    help="1 = Caja primaria (estándar), 2-8 = Niveles superiores de empaque"
)

# Generate button
if st.button("🚀 Generar DUN-14", type="primary"):
    if not ean13:
        st.error("⚠️ Por favor ingresa un código EAN-13")
        st.session_state.generated_dun14 = None
    elif not validate_ean13(ean13):
        st.error("⚠️ El código EAN-13 debe tener exactamente 13 dígitos numéricos")
        st.session_state.generated_dun14 = None
    else:
        try:
            # Generate DUN-14
            dun14 = generate_dun14(ean13, packaging_level)
            st.session_state.generated_dun14 = dun14
            st.session_state.display_ean13 = ean13
            st.session_state.display_packaging_level = packaging_level
            st.session_state.display_pieces = pieces
        except Exception as e:
            st.error(f"❌ Error al generar el código: {str(e)}")
            st.session_state.generated_dun14 = None

if st.session_state.generated_dun14:
    dun14 = st.session_state.generated_dun14
    disp_ean13 = st.session_state.get('display_ean13', ean13)
    disp_packaging_level = st.session_state.get('display_packaging_level', packaging_level)
    disp_pieces = st.session_state.get('display_pieces', pieces)

    # Display result
    st.markdown(f"""
    <div class='result-container'>
        <div class='result-label'>✅ Código DUN-14 Generado</div>
        <div class='dun14-display'>{dun14}</div>
        <div class='result-breakdown'>
            Nivel de Empaque: {disp_packaging_level} | Código Base: {disp_ean13[:12]} | Dígito Verificador: {dun14[-1]}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Copy section for DUN-14 code
    col_copy1, col_copy2, col_copy3 = st.columns([1, 2, 1])
    with col_copy2:
        st.markdown("<p style='text-align: center; color: #6c757d; font-size: 0.9rem; margin-bottom: 0.2rem;'>Haz clic en el ícono de la derecha para copiar:</p>", unsafe_allow_html=True)
        st.code(dun14, language=None)
    
    
    # Generate barcode with ITF-14 bearer bars
    st.markdown("### 📊 Código de Barras ITF-14")
    
    try:
        # Create ITF-14 barcode
        ITF = barcode.get_barcode_class('itf')
        itf = ITF(dun14, writer=ImageWriter())
        
        # Generate barcode image
        buffer = BytesIO()
        itf.write(buffer, options={
            'module_width': 0.35,
            'module_height': 18.0,
            'font_size': 16,
            'text_distance': 6,
            'quiet_zone': 8.0
        })
        buffer.seek(0)
        
        # Open the barcode image
        barcode_image = Image.open(buffer)
        
        # Add ITF-14 bearer bars (characteristic black border)
        barcode_with_border = add_itf14_bearer_bars(barcode_image, border_width=12)
        
        # Display barcode with border
        st.image(barcode_with_border, use_container_width=True)
        
        # Save bordered barcode to buffer for download
        download_buffer = BytesIO()
        barcode_with_border.save(download_buffer, format='PNG')
        download_buffer.seek(0)
        
        # Download button for barcode
        st.download_button(
            label="📥 Descargar código de barras ITF-14",
            data=download_buffer,
            file_name=f"ITF14_DUN14_{dun14}.png",
            mime="image/png"
        )
        
    except Exception as e:
        st.warning(f"No se pudo generar el código de barras: {str(e)}")
    
    # Breakdown information
    breakdown = format_dun14_breakdown(dun14)
    
    st.markdown("### 📝 Desglose del Código")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Nivel de Empaque", breakdown['packaging_level'])
    
    with col2:
        st.metric("Código Base", breakdown['base_code'])
    
    with col3:
        st.metric("Dígito Verificador", breakdown['check_digit'])
    
    # Additional info
    st.info(f"""
    **ℹ️ Información del empaque:**
    - Producto: EAN-13 {disp_ean13}
    - Cantidad: {disp_pieces} piezas
    - DUN-14: {dun14}
    
    Este código debe imprimirse en formato ITF-14 (con marco negro) en las caras laterales de las cajas.
    """)

# Information section
st.markdown("---")
st.markdown("### ℹ️ ¿Qué es el DUN-14?")

st.markdown("""
El **DUN-14** (también conocido como GTIN-14 o EAN-14) es un código de 14 dígitos que identifica 
empaques colectivos o cajas de productos. Mientras que el EAN-13 identifica la pieza individual, 
el DUN-14 le indica al sistema logístico cuántas unidades contiene cada caja.

**Estructura del código:**
- **Dígito 1:** Nivel de empaque (1-8, normalmente 1 para cajas primarias)
- **Dígitos 2-13:** Primeros 12 dígitos del código EAN-13
- **Dígito 14:** Dígito verificador calculado con algoritmo Módulo 10

**Formato de impresión:** ITF-14 con marco negro grueso (bearer bars) que protege el código durante el escaneo.
""")

# Footer
st.markdown("""
<div class='footer'>
    <p><strong>Generador de Códigos DUN-14</strong> | Cumple con estándares GS1</p>
    <p>Desarrollado para Mercado Libre | ITF-14 con Bearer Bars</p>
</div>
""", unsafe_allow_html=True)
