"use client";

import { useState } from 'react';

export default function Home() {
  const [formData, setFormData] = useState({
    avatar: '',
    personalInfo: { firstName: '', lastName: '', jobTitle: '', email: '', phone: '', location: '' },
    summary: '',
    skills: '',
    languages: '',
    experience: [{ title: '', company: '', startDate: '', endDate: '', description: '' }],
    education: [{ degree: '', school: '', year: '' }]
  });

  const [loading, setLoading] = useState(false);
  const [pdfUrl, setPdfUrl] = useState<string | null>(null);

  const handlePersonalInfo = (e: any) => {
    setFormData({...formData, personalInfo: {...formData.personalInfo, [e.target.name]: e.target.value}});
  }

  const handleExpChange = (index: number, e: any) => {
    const newExp = [...formData.experience];
    newExp[index][e.target.name as keyof typeof newExp[0]] = e.target.value;
    setFormData({...formData, experience: newExp});
  }

  const handleEduChange = (index: number, e: any) => {
    const newEdu = [...formData.education];
    newEdu[index][e.target.name as keyof typeof newEdu[0]] = e.target.value;
    setFormData({...formData, education: newEdu});
  }

  const handleImageUpload = (e: any) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setFormData({ ...formData, avatar: reader.result as string });
      };
      reader.readAsDataURL(file);
    }
  }

  const addExperience = () => setFormData({...formData, experience: [...formData.experience, { title: '', company: '', startDate: '', endDate: '', description: '' }]});
  const addEducation = () => setFormData({...formData, education: [...formData.education, { degree: '', school: '', year: '' }]});

  const generatePDF = async () => {
    setLoading(true);
    try {
      const payload = {
        ...formData,
        skills: formData.skills.split(',').map(s => ({name: s.trim()})).filter(s => s.name),
        languages: formData.languages.split(',').map(l => {
          const parts = l.split('-');
          return { name: parts[0]?.trim() || l.trim(), level: parts[1]?.trim() || '' };
        }).filter(l => l.name)
      };

      const res = await fetch('/api/generate-cv', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      
      if (!res.ok) throw new Error("Yuklanishda ulanish xatoligi.");
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      setPdfUrl(url);
    } catch (error: any) {
      alert("Xato: " + error.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-container">
      {/* Chap Tomon - Forma */}
      <div className="glass-panel" style={{ padding: '2rem', height: '90vh', overflowY: 'auto' }}>
         <h2 className="heading-primary" style={{marginBottom: '1.5rem', color: 'var(--primary)'}}>Shaxsiy Ma'lumot va Rasm</h2>
         
         <div style={{ marginBottom: '2rem', display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
           <div style={{ width: '80px', height: '80px', borderRadius: '50%', backgroundColor: 'var(--primary-light)', border: '2px dashed var(--primary)', display: 'flex', justifyContent: 'center', alignItems: 'center', overflow: 'hidden' }}>
             {formData.avatar ? 
                <img src={formData.avatar} alt="Avatar" style={{width: '100%', height: '100%', objectFit: 'cover'}}/> : 
                <span style={{color: 'var(--primary)', fontSize: '1.8rem'}}>📸</span>}
           </div>
           <div>
             <label className="btn btn-outline" style={{ cursor: 'pointer', fontSize: '0.9rem', padding: '0.5rem 1rem' }}>
               Rasm Yuklash
               <input type="file" accept="image/*" onChange={handleImageUpload} style={{display: 'none'}}/>
             </label>
             <p style={{fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.5rem'}}>Ajoyib kvadrat / portret rasm yuklang!</p>
           </div>
         </div>

         <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }} className="input-group">
           <div><label className="input-label">Ism</label><input name="firstName" placeholder="Alisher" onChange={handlePersonalInfo} className="input-field" /></div>
           <div><label className="input-label">Familiya</label><input name="lastName" placeholder="Navoiy" onChange={handlePersonalInfo} className="input-field" /></div>
         </div>
         <div className="input-group">
           <label className="input-label">Soha / Kasb</label><input name="jobTitle" placeholder="Frontend Dasturchi" onChange={handlePersonalInfo} className="input-field" />
         </div>
         <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }} className="input-group">
           <div><label className="input-label">Elektron Pochta</label><input name="email" placeholder="example@mail.com" onChange={handlePersonalInfo} className="input-field" /></div>
           <div><label className="input-label">Telefon Raqam</label><input name="phone" placeholder="+998 90 123 45 67" onChange={handlePersonalInfo} className="input-field" /></div>
         </div>
         <div className="input-group">
           <label className="input-label">Manzil / Shahar</label><input name="location" placeholder="Toshkent, O'zbekiston" onChange={handlePersonalInfo} className="input-field" />
         </div>

         <div className="input-group" style={{marginTop: '2rem'}}>
           <h2 className="heading-primary" style={{marginBottom: '1rem', color: 'var(--primary)', borderBottom: '2px solid var(--border-color)', paddingBottom: '0.5rem'}}>Professional Xulosa</h2>
           <textarea placeholder="O'zingiz va tajribangiz haqida qisqacha yozing..." className="input-field" style={{ minHeight: '80px' }} onChange={(e) => setFormData({...formData, summary: e.target.value})}></textarea>
         </div>

         <div className="input-group" style={{marginTop: '2rem'}}>
           <h2 className="heading-primary" style={{marginBottom: '1.5rem', color: 'var(--primary)', borderBottom: '2px solid var(--border-color)', paddingBottom: '0.5rem'}}>Ko'nikma va Tillar</h2>
           <label className="input-label">Asosiy Skills (vergul bilan ajrating)</label>
           <input placeholder="React, Node.js, Muloqot" className="input-field" style={{marginBottom: '1rem'}} onChange={(e) => setFormData({...formData, skills: e.target.value})} />
           <label className="input-label">Tillar (Til va Darajasini '-' bilan yozing)</label>
           <input placeholder="Inglizcha - B2, Ruscha - C1" className="input-field" onChange={(e) => setFormData({...formData, languages: e.target.value})} />
         </div>

         <div className="input-group" style={{marginTop: '2rem'}}>
           <h2 className="heading-primary" style={{marginBottom: '1rem', color: 'var(--primary)', borderBottom: '2px solid var(--border-color)', paddingBottom: '0.5rem'}}>Tajriba (Experience)</h2>
           {formData.experience.map((exp, index) => (
             <div key={index} style={{ marginBottom: '1rem', padding: '1.5rem', background: 'rgba(0,0,0,0.02)', borderRadius: '12px', border: '1px solid var(--border-color)' }}>
                <input name="title" placeholder="Lavozim nomi" className="input-field" style={{marginBottom:'0.8rem'}} onChange={(e) => handleExpChange(index, e)}/>
                <input name="company" placeholder="Kompaniya Nomi" className="input-field" style={{marginBottom:'0.8rem'}} onChange={(e) => handleExpChange(index, e)}/>
                <div style={{ display: 'flex', gap: '1rem', marginBottom:'0.8rem' }}>
                  <input name="startDate" placeholder="Yil-dan" className="input-field" onChange={(e) => handleExpChange(index, e)}/>
                  <input name="endDate" placeholder="Yil-gacha o/y Present" className="input-field" onChange={(e) => handleExpChange(index, e)}/>
                </div>
                <textarea name="description" placeholder="Vazifalar va mas`uliyat..." className="input-field" onChange={(e) => handleExpChange(index, e)}></textarea>
             </div>
           ))}
           <button onClick={addExperience} className="btn btn-outline" style={{padding: '0.5rem 1rem', fontSize: '0.9rem'}}>+ Yana Ish Qo'shish</button>
         </div>

         <div className="input-group" style={{marginTop: '2rem', paddingBottom: '2rem'}}>
           <h2 className="heading-primary" style={{marginBottom: '1rem', color: 'var(--primary)', borderBottom: '2px solid var(--border-color)', paddingBottom: '0.5rem'}}>Ta'lim (Education)</h2>
           {formData.education.map((edu, index) => (
             <div key={index} style={{ marginBottom: '1rem', padding: '1.5rem', background: 'rgba(0,0,0,0.02)', borderRadius: '12px', border: '1px solid var(--border-color)' }}>
                <input name="degree" placeholder="Daraja/Mutaxassislik" className="input-field" style={{marginBottom:'0.8rem'}} onChange={(e) => handleEduChange(index, e)}/>
                <input name="school" placeholder="Muassasa nomi" className="input-field" style={{marginBottom:'0.8rem'}} onChange={(e) => handleEduChange(index, e)}/>
                <input name="year" placeholder="O'qish yillari" className="input-field" onChange={(e) => handleEduChange(index, e)}/>
             </div>
           ))}
           <button onClick={addEducation} className="btn btn-outline" style={{padding: '0.5rem 1rem', fontSize: '0.9rem'}}>+ Yana O'qish Qo'shish</button>
         </div>
      </div>

      {/* O'ng Tomon - CV Preview */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', height: '90vh' }}>
         <div className="glass-panel" style={{ padding: '1.5rem', textAlign: 'center' }}>
            <h2 className="heading-primary" style={{marginBottom: '1rem'}}>PDF Tayyormi?</h2>
            <button className="btn btn-primary" onClick={generatePDF} disabled={loading} style={{width: '100%', fontSize: '1.1rem', padding: '1.2rem', display: 'flex', justifyContent: 'center', gap: '0.5rem'}}>
              {loading ? "Chizilmoqda..." : <><span>🚀</span> To'liq Dizaynni Generate Qilish</>}
            </button>
         </div>

         <div className="glass-panel" style={{ flexGrow: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
           {pdfUrl ? (
             <iframe src={pdfUrl} style={{ width: '100%', height: '100%', border: 'none', borderRadius: '12px', flexGrow:1 }} />
           ) : (
             <div style={{ flexGrow: 1, display: 'flex', justifyContent: 'center', alignItems: 'center', backgroundColor: '#f1f5f9' }}>
                <p style={{color: 'var(--text-muted)'}}>CV'ning go'zal ikonkalar va silliq liniyalarli aslini kuting...</p>
             </div>
           )}
         </div>
      </div>
    </div>
  );
}
