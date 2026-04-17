from flask import Flask, request, send_file
import io
import base64
from fpdf import FPDF
from PIL import Image, ImageDraw

def process_avatar(base64_string):
    try:
        header, encoded = base64_string.split(",", 1)
        image_data = base64.b64decode(encoded)
        img = Image.open(io.BytesIO(image_data)).convert("RGBA")
        
        w, h = img.size
        min_dim = min(w, h)
        left = (w - min_dim)/2
        top = (h - min_dim)/2
        img = img.crop((left, top, left + min_dim, top + min_dim))
        img = img.resize((300, 300), Image.Resampling.LANCZOS)
        
        mask = Image.new("L", (300, 300), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, 300, 300), fill=255)
        
        output = Image.new("RGBA", (300, 300), (248, 250, 252, 255))
        output.paste(img, (0, 0), mask)
        
        out_byte = io.BytesIO()
        output.save(out_byte, format="PNG")
        out_byte.seek(0)
        return out_byte
    except Exception as e:
        print("Avatar xato", e)
        return None

def save_svg_icons():
    mail = "<svg viewBox='0 0 24 24' fill='none' stroke='#3b82f6' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'><rect x='2' y='4' width='20' height='16' rx='2' ry='2'></rect><path d='m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7'></path></svg>"
    phone = "<svg viewBox='0 0 24 24' fill='none' stroke='#3b82f6' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'><path d='M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z'></path></svg>"
    loc = "<svg viewBox='0 0 24 24' fill='none' stroke='#3b82f6' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'><path d='M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z'></path><circle cx='12' cy='10' r='3'></circle></svg>"
    with open('/tmp/cv_mail.svg', 'w') as f: f.write(mail)
    with open('/tmp/cv_phone.svg', 'w') as f: f.write(phone)
    with open('/tmp/cv_loc.svg', 'w') as f: f.write(loc)

def create_cv_pdf(data):
    save_svg_icons()
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=False)
    
    pdf.set_fill_color(248, 250, 252) 
    pdf.rect(0, 0, 75, 297, 'F')
    
    LEFT_W = 75
    RIGHT_X = 82
    RIGHT_W = 115
    
    avatar = data.get('avatar')
    current_y = 18
    if avatar:
        img_bytes = process_avatar(avatar)
        if img_bytes:
            AV_SIZE = 36
            AV_X = (LEFT_W - AV_SIZE) / 2
            pdf.image(img_bytes, x=AV_X, y=current_y, w=AV_SIZE, h=AV_SIZE)
            current_y += AV_SIZE + 6
            
    pdf.set_xy(0, current_y)
    info = data.get('personalInfo', {})
    
    pdf.set_font('Helvetica', 'B', 19)
    pdf.set_text_color(15, 23, 42)
    name_str = f"{info.get('firstName', '').upper()} \n {info.get('lastName', '').upper()}"
    pdf.multi_cell(LEFT_W, 8, name_str, align='C')
    current_y = pdf.get_y() + 6
    
    if info.get('jobTitle'):
        pdf.set_xy(0, current_y)
        pdf.set_font('Helvetica', 'B', 9)
        pdf.set_text_color(59, 130, 246)
        pdf.multi_cell(LEFT_W, 5, info.get('jobTitle', '').upper(), align='C')
        current_y = pdf.get_y() + 8

    CONTACT_L_MARGIN = 12
    pdf.set_font('Helvetica', '', 8.5)
    pdf.set_text_color(51, 65, 85)
    
    if info.get('email'):
        pdf.image('/tmp/cv_mail.svg', x=CONTACT_L_MARGIN, y=current_y+0.5, w=3.5)
        pdf.set_xy(CONTACT_L_MARGIN + 6, current_y)
        pdf.multi_cell(LEFT_W - 20, 4.5, info.get('email'))
        current_y = pdf.get_y() + 3
        
    if info.get('phone'):
        pdf.image('/tmp/cv_phone.svg', x=CONTACT_L_MARGIN, y=current_y+0.5, w=3.5)
        pdf.set_xy(CONTACT_L_MARGIN + 6, current_y)
        pdf.multi_cell(LEFT_W - 20, 4.5, info.get('phone'))
        current_y = pdf.get_y() + 3
        
    if info.get('location'):
        pdf.image('/tmp/cv_loc.svg', x=CONTACT_L_MARGIN, y=current_y+0.5, w=3.5)
        pdf.set_xy(CONTACT_L_MARGIN + 6, current_y)
        pdf.multi_cell(LEFT_W - 20, 4.5, info.get('location'))
        current_y = pdf.get_y() + 10
        
    if data.get('skills'):
        pdf.set_xy(CONTACT_L_MARGIN, current_y)
        pdf.set_font('Helvetica', 'B', 12)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(LEFT_W - 20, 6, "SKILLS")
        pdf.ln(7)
        pdf.set_font('Helvetica', 'B', 9.5)
        for skill in data.get('skills', []):
            cur_y = pdf.get_y()
            pdf.set_fill_color(59, 130, 246)
            pdf.ellipse(CONTACT_L_MARGIN, cur_y+2, 1.2, 1.2, 'F')
            pdf.set_xy(CONTACT_L_MARGIN+4, cur_y)
            pdf.set_text_color(71, 85, 105)
            pdf.multi_cell(LEFT_W - 20, 5, skill.get('name', ''))
            
        current_y = pdf.get_y() + 10
        
    if data.get('languages'):
        pdf.set_xy(CONTACT_L_MARGIN, current_y)
        pdf.set_font('Helvetica', 'B', 12)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(LEFT_W - 20, 6, "LANGUAGES")
        pdf.ln(7)
        for lang in data.get('languages', []):
            pdf.set_x(CONTACT_L_MARGIN)
            pdf.set_font('Helvetica', 'B', 9.5)
            pdf.set_text_color(71, 85, 105)
            name_len = 30
            pdf.cell(name_len, 5, lang.get('name', ''))
            pdf.set_font('Helvetica', '', 9.5)
            pdf.set_text_color(148, 163, 184)
            pdf.cell(LEFT_W - 20 - name_len, 5, lang.get('level', ''), align='R')
            pdf.ln(6)


    right_curr_y = 25
    def draw_section_header(title, y_pos):
        pdf.set_fill_color(59, 130, 246)
        pdf.rect(RIGHT_X, y_pos+1.5, 2.5, 5, 'F')
        pdf.set_xy(RIGHT_X + 5, y_pos)
        pdf.set_font('Helvetica', 'B', 14)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(RIGHT_W, 8, title)
        return pdf.get_y() + 10

    if data.get('summary'):
        right_curr_y = draw_section_header("PROFILE SUMMARY", right_curr_y)
        pdf.set_xy(RIGHT_X, right_curr_y)
        pdf.set_font('Helvetica', '', 10)
        pdf.set_text_color(71, 85, 105)
        pdf.multi_cell(RIGHT_W, 5.5, data.get('summary', '').replace('\n', ' '))
        right_curr_y = pdf.get_y() + 12

    exp_list = [e for e in data.get('experience', []) if e.get('title') and e.get('company')]
    if exp_list:
        right_curr_y = draw_section_header("PROFESSIONAL EXPERIENCE", right_curr_y)
        T_X = RIGHT_X + 2     
        TXT_X = RIGHT_X + 8   
        for i, exp in enumerate(exp_list):
            pdf.set_fill_color(255, 255, 255)
            pdf.set_draw_color(59, 130, 246)
            pdf.set_line_width(0.8)
            dot_y = right_curr_y + 1.5
            pdf.ellipse(T_X - 1.5, dot_y, 3, 3, 'FD')
            
            pdf.set_xy(TXT_X, right_curr_y)
            pdf.set_font('Helvetica', 'B', 12)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(RIGHT_W - 10, 5.5, exp.get('title', ''))
            after_title_y = pdf.get_y()
            
            pdf.set_xy(TXT_X, after_title_y + 1)
            pdf.set_font('Helvetica', 'B', 10)
            pdf.set_text_color(59, 130, 246)
            pdf.cell(65, 5, exp.get('company', ''))
            
            pdf.set_font('Helvetica', 'I', 9)
            pdf.set_text_color(148, 163, 184)
            date_str = f"{exp.get('startDate', '')} - {exp.get('endDate', '')}"
            pdf.cell(RIGHT_W - 75, 5, date_str, align='R')
            
            after_comp_y = pdf.get_y() + 6
            
            pdf.set_xy(TXT_X, after_comp_y)
            pdf.set_font('Helvetica', '', 10)
            pdf.set_text_color(71, 85, 105)
            pdf.multi_cell(RIGHT_W - 10, 5, exp.get('description', ''))
            end_block_y = pdf.get_y() + 6
            
            if i < len(exp_list) - 1:
                pdf.set_draw_color(203, 213, 225)
                pdf.set_line_width(0.3)
                pdf.line(T_X, dot_y + 4, T_X, end_block_y + 1)
            right_curr_y = end_block_y
        right_curr_y += 8
            
    edu_list = [e for e in data.get('education', []) if e.get('degree') and e.get('school')]
    if edu_list:
        right_curr_y = draw_section_header("EDUCATION & CERTIFICATES", right_curr_y)
        T_X = RIGHT_X + 2 
        TXT_X = RIGHT_X + 8 
        for i, edu in enumerate(edu_list):
            pdf.set_fill_color(255, 255, 255)
            pdf.set_draw_color(59, 130, 246)
            pdf.set_line_width(0.8)
            dot_y = right_curr_y + 1.5
            pdf.ellipse(T_X - 1.5, dot_y, 3, 3, 'FD')
            
            pdf.set_xy(TXT_X, right_curr_y)
            pdf.set_font('Helvetica', 'B', 10)
            pdf.set_text_color(59, 130, 246)
            pdf.cell(65, 5, edu.get('school', ''))
            
            pdf.set_font('Helvetica', 'I', 9)
            pdf.set_text_color(148, 163, 184)
            pdf.cell(RIGHT_W - 75, 5, edu.get('year', ''), align='R')
            
            after_comp_y = pdf.get_y() + 6
            
            pdf.set_xy(TXT_X, after_comp_y)
            pdf.set_font('Helvetica', 'B', 12)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(RIGHT_W - 10, 5.5, edu.get('degree', ''))
            end_block_y = pdf.get_y() + 6
            
            if i < len(edu_list) - 1:
                pdf.set_draw_color(203, 213, 225)
                pdf.set_line_width(0.3)
                pdf.line(T_X, dot_y + 4, T_X, end_block_y + 1)
            right_curr_y = end_block_y

    return bytes(pdf.output())

app = Flask(__name__)

@app.route('/api/generate-cv', methods=['POST'])
def generate_cv():
    data = request.json
    try:
        pdf_bytes = create_cv_pdf(data)
        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name='Premium_CV.pdf'
        )
    except Exception as e:
        return {"error": str(e)}, 500
