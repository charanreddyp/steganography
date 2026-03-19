import streamlit as st
from PIL import Image
import base64
from io import BytesIO
import uuid

# Set page config as the first Streamlit command
st.set_page_config(page_title="Image Steganography", page_icon="🔒", layout="wide")

# Custom CSS for enhanced UI
st.markdown(
    """
<style>
    .main {
        background-color: #f0f2f6;
        padding: 20px;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: bold;
        border: none;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .stTextInput>div>input {
        border-radius: 8px;
        border: 1px solid #ccc;
        padding: 10px;
    }
    .stFileUploader>div>div>button {
        background-color: #008CBA;
        color: white;
        border-radius: 8px;
    }
    .stFileUploader>div>div>button:hover {
        background-color: #006d94;
    }
    .card {
        background-color: white;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    .title {
        font-size: 2.5em;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 20px;
    }
    .subtitle {
        font-size: 1.5em;
        color: #34495e;
        margin-top: 20px;
    }
    .stMarkdown {
        line-height: 1.6;
    }
    .download-link {
        display: inline-block;
        margin-top: 10px;
        color: #008CBA;
        font-weight: bold;
        text-decoration: none;
    }
    .download-link:hover {
        text-decoration: underline;
    }
</style>
""",
    unsafe_allow_html=True,
)


# Function to encode the message into the image
def encode_message(message, image):
    encoded_image = image.copy()
    encoded_image.putdata(encode_data(image, message))

    # Save the encoded image with a unique filename
    unique_filename = f"encoded_{uuid.uuid4().hex}.png"
    encoded_image.save(unique_filename)

    st.session_state["encoded_image_path"] = unique_filename
    st.success("Message encoded successfully!")
    # show_encoded_image(unique_filename)


# Function to decode the hidden message from the image
def decode_message(image):
    decoded_message = decode_data(image)
    st.session_state["decoded_message"] = decoded_message
    st.info(f"**Hidden Message:** {decoded_message}")
    show_decoded_image(image)


# Function to display the encoded image and provide download link
def show_encoded_image(image_path):
    encoded_image = Image.open(image_path)
    st.image(encoded_image, caption="Encoded Image", use_container_width=True)

    buffered = BytesIO()
    encoded_image.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()

    href = f'<a href="data:image/png;base64,{img_str}" download="{image_path}" class="download-link">Download Encoded Image</a>'
    st.markdown(href, unsafe_allow_html=True)


# Function to display the decoded image
def show_decoded_image(decoded_image):
    st.image(decoded_image, caption="Decoded Image", use_container_width=True)


# Function to encode data into the image
def encode_data(image, data):
    data = data + "$"  # Delimiter to mark end of message
    data_bin = "".join(format(ord(char), "08b") for char in data)
    pixels = list(image.getdata())
    encoded_pixels = []
    index = 0

    for pixel in pixels:
        if index < len(data_bin):
            red_pixel = pixel[0]
            new_pixel = (red_pixel & 254) | int(data_bin[index])
            encoded_pixels.append((new_pixel, pixel[1], pixel[2]))
            index += 1
        else:
            encoded_pixels.append(pixel)

    return encoded_pixels


# Function to decode data from the image
def decode_data(image):
    pixels = list(image.getdata())
    data_bin = ""

    for pixel in pixels:
        data_bin += bin(pixel[0])[-1]

    data = ""
    for i in range(0, len(data_bin), 8):
        byte = data_bin[i : i + 8]
        data += chr(int(byte, 2))
        if data[-1] == "$":
            break

    return data[:-1]  # Remove delimiter


# Tabbed interface
tabs = st.tabs(["Steganography Tool", "About Project"])

# Steganography Tool Tab
with tabs[0]:
    st.markdown(
        '<div class="title"> LSB Steganography for Secure Image Communication</div>', unsafe_allow_html=True
    )
    st.markdown(
        "Hide secret messages in images or reveal hidden messages with ease!",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 1], gap="large")

    # Encode Section
    with col1:
        st.markdown(
            '<div class="card"><div class="subtitle">Encode Message</div>',
            unsafe_allow_html=True,
        )
        message = st.text_input(
            "Enter Secret Message", placeholder="Type your secret message here..."
        )
        image_file = st.file_uploader(
            "Upload Image", type=["png", "jpg", "jpeg"], key="encode_uploader"
        )

        if st.button("Encode Message", disabled=not (message and image_file)):
            if message and image_file:
                try:
                    image = Image.open(image_file).convert("RGB")
                    encode_message(message, image)
                except Exception as e:
                    st.error(f"Error encoding image: {str(e)}")
        st.markdown("</div>", unsafe_allow_html=True)

    # Display Encoded Image
    with col2:
        st.markdown(
            '<div class="card"><div class="subtitle">Encoded Result</div>',
            unsafe_allow_html=True,
        )
        if "encoded_image_path" in st.session_state:
            show_encoded_image(st.session_state["encoded_image_path"])
        else:
            st.write("Upload an image and enter a message to encode.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    col3, col4 = st.columns([1, 1], gap="large")

    # Decode Section
    with col3:
        st.markdown(
            '<div class="card"><div class="subtitle">Decode Message</div>',
            unsafe_allow_html=True,
        )
        decode_image_file = st.file_uploader(
            "Upload Encoded Image", type=["png", "jpg", "jpeg"], key="decode_uploader"
        )

        if st.button("Decode Message", disabled=not decode_image_file):
            if decode_image_file:
                try:
                    decode_image = Image.open(decode_image_file).convert("RGB")
                    decode_message(decode_image)
                except Exception as e:
                    st.error(f"Error decoding image: {str(e)}")
        st.markdown("</div>", unsafe_allow_html=True)

    # Display Decoded Image and Message
    with col4:
        st.markdown(
            '<div class="card"><div class="subtitle">Decoded Result</div>',
            unsafe_allow_html=True,
        )
        if "decoded_message" in st.session_state:
            st.info(f"**Hidden Message:** {st.session_state['decoded_message']}")
        else:
            st.write("Upload an encoded image to decode.")
        st.markdown("</div>", unsafe_allow_html=True)

# About Project Tab
with tabs[1]:
    st.markdown(
        '<div class="title">About the Steganography Project</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Abstract")
    st.write(
        """
    This project implements an image steganography tool that enables users to hide secret messages within digital images and retrieve them without noticeable distortion. Utilizing the Least Significant Bit (LSB) technique, the tool embeds textual data into the pixel values of an image, ensuring the hidden information is imperceptible to the human eye. The application, built with Streamlit and Python, provides an intuitive interface for encoding and decoding messages, making steganography accessible for secure communication and data concealment.
    """
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Introduction")
    st.write(
        """
    Steganography is the art and science of hiding information within seemingly innocuous media, such as images, audio, or video files, to ensure secure communication. Unlike cryptography, which scrambles data to make it unreadable, steganography conceals the existence of the data itself. This project focuses on image steganography, leveraging the LSB technique to embed messages in the red channel of RGB images. The tool is designed for educational purposes, demonstrating how steganography can be applied in real-world scenarios for secure data exchange.
    """
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Use Cases")
    st.write(
        """
    - **Secure Communication**: Share sensitive information, such as passwords or confidential messages, by embedding them in images shared over public channels.
    - **Digital Watermarking**: Embed ownership or copyright information in images to protect intellectual property without visible alterations.
    - **Covert Data Storage**: Store sensitive data within images for archival purposes, ensuring the data remains hidden from unauthorized access.
    - **Educational Tool**: Teach concepts of data security, image processing, and information hiding in academic settings.
    - **Forensic Analysis**: Hide metadata or case details in images for secure transmission in law enforcement or investigative contexts.
    """
    )
    st.markdown("</div>", unsafe_allow_html=True)
