from flask import Flask, render_template, request, redirect, url_for
import os
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Mengatur lokasi database agar masuk ke folder yang benar
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'drakor.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ================= TABEL-TABEL DATABASE =================

# 1. Tabel Utama untuk Menyimpan Semua Drakor (Official Chanssa & Rekomendasi User)
class Drama(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    judul = db.Column(db.String(150), nullable=False)
    rating = db.Column(db.Float, default=0.0)
    genre = db.Column(db.String(200), nullable=False) # Disimpan sebagai teks dipisah koma (cth: "Action, Romance")
    tahun = db.Column(db.String(10), nullable=False)
    nonton_di = db.Column(db.String(100), nullable=False, default='-')
    sinopsis = db.Column(db.Text, nullable=False)
    poster = db.Column(db.Text, nullable=False)
    ditambahkan_by = db.Column(db.String(50), default='Chanssa') # Mengunci identitas pembuat list!

# 2. Tabel untuk Watchlist (Daftar Mau Nonton)
class Watchlist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama_user = db.Column(db.String(50), nullable=False)
    judul_drakor = db.Column(db.String(100), nullable=False)

# 3. Tabel untuk Komentar 
class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    drakor_id = db.Column(db.Integer, nullable=False)
    isi = db.Column(db.Text, nullable=False) # Menyimpan string format "Nama: Isi Komentar"


# ================= DATA AWAL CHANSSA (70 JUDUL) =================
DATA_MENTAH_CHANSSA = [
    {'judul': 'Chief Detective 1958', 'rating': 4.5, 'genre': 'Action, Crime, Period Drama', 'tahun':'2024', 'nonton_di': 'Disney+ Hotstar', 'sinopsis': 'Prekuel legalisir tentang perjuangan detektif muda menegakkan keadilan di tahun 1950-an.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/b/b5/Chief_Detective_1958.png'},
    {'judul': 'High School Return of a Gangster', 'rating': 4.3, 'genre': 'Fantasy, Youth, Life', 'tahun':'2024', 'nonton_di': 'Viu', 'sinopsis': 'Jiwa seorang gangster tangguh yang terjebak secara misterius di dalam tubuh siswa SMA.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/0/07/High_School_Return_of_a_Gangster.png'},
    {'judul': 'Lovely Runner', 'rating': 4.9, 'genre': 'Romance, Fantasy, Time Travel', 'tahun':'2024', 'nonton_di': 'Viu, Vidio', 'sinopsis': 'Kisah perjalanan waktu seorang fans demi menyelamatkan idola favoritnya dari nasib tragis.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/6/67/Lovely_Runner.png'},
    {'judul': 'The Chairman is Level 9', 'rating': 3.7, 'genre': 'Youth, Mystery, School', 'tahun':'2024', 'nonton_di': 'Viu', 'sinopsis': 'Dinamika persaingan keras dan rahasia gelap di antara para siswa di sebuah sekolah elit.', 'poster': 'https://wiki.d-addicts.com/images/thumb/7/74/The_Chairman_of_Class_9.jpg/600px-The_Chairman_of_Class_9.jpg'},
    {'judul': 'Touch Your Heart', 'rating': 5.0, 'genre': 'Romance, Comedy, Law', 'tahun':'2019', 'nonton_di': 'Netflix, Viu, WeTV', 'sinopsis': 'Romansa manis antara aktris populer dan pengacara dingin di sebuah firma hukum.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/9/97/TouchYourHeart_PromoPoster.jpg'},
    {'judul': 'Goblin', 'rating': 4.0, 'genre': 'Fantasy, Romance, Melodrama', 'tahun':'2016', 'nonton_di': 'Netflix, Viu, Vidio', 'sinopsis': 'Sosok pelindung jiwa yang mencari pengantin manusia untuk mengakhiri kutukan keabadiannya.', 'poster': 'https://image.tmdb.org/t/p/original/t3hIiLmVJ1ZfinIUI4yyNv72wJe.jpg'},
    {'judul': 'Miss Night and Day', 'rating': 4.0, 'genre': 'Comedy, Fantasy, Romance', 'tahun':'2024', 'nonton_di': 'Netflix', 'sinopsis': 'Wanita yang berubah menjadi tua di siang hari dan kembali muda di malam hari secara ajaib.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/1/11/Miss_Night_and_Day_%28poster%29.png'},
    {'judul': 'Serendipity\'s Embrace', 'rating': 5.0, 'genre': 'Romance, Youth, Comedy', 'tahun':'2024', 'nonton_di': 'Viu', 'sinopsis': 'Pertemuan kembali yang tak terduga dengan cinta pertama setelah sepuluh tahun berpisah.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/a/a8/Serendipity%27s_Embrace_poster.png'},
    {'judul': 'Tvn Opening: Our Beautiful Summer', 'rating': 5.0, 'genre': 'Drama, Youth, Coming of Age', 'tahun':'2024', 'nonton_di': 'Viu', 'sinopsis': 'Potret persahabatan remaja di musim panas yang menyimpan luka dan rahasia mendalam.', 'poster': 'https://image.tmdb.org/t/p/original/p3sFU8pvhsGGovK4doljciHaXWa.jpg'},
    {'judul': 'Move to Heaven', 'rating': 4.7, 'genre': 'Life, Drama, Family', 'tahun':'2021', 'nonton_di': 'Netflix', 'sinopsis': 'Kisah emosional penghapus trauma yang menyampaikan pesan terakhir dari mereka yang telah tiada.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/c/cb/Move_to_Heaven_poster.jpg'},
    {'judul': 'No Gain No Love', 'rating': 4.1, 'genre': 'Romance, Comedy, Business', 'tahun':'2024', 'nonton_di': 'Prime Video', 'sinopsis': 'Seorang wanita yang nekat memalsukan pernikahan demi mengejar karir di perusahaannya.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/7/7f/No_Gain_No_Love.png'},
    {'judul': 'The Trauma Code', 'rating': 5.0, 'genre': 'Medical, Drama, Action', 'tahun':'2025', 'nonton_di': 'Netflix', 'sinopsis': 'Aksi medis dokter bedah jenius yang menangani kasus-kasus darurat paling mustahil.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/9/97/The_Trauma_Code_Heroes_on_Call_poster.png'},
    {'judul': 'Melo Movie', 'rating': 4.9, 'genre': 'Romance, Life, Comedy', 'tahun':'2025', 'nonton_di': 'Netflix', 'sinopsis': 'Drama romantis tentang perjuangan dan cinta orang-orang di balik layar industri perfilman.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/7/7a/Melo_Movie_poster.png'},
    {'judul': 'Go Back Couple', 'rating': 5.0, 'genre': 'Fantasy, Romance, Slice of Life', 'tahun':'2017', 'nonton_di': 'Netflix, Viu', 'sinopsis': 'Pasangan yang bercerai dan kembali ke masa lalu untuk memperbaiki pilihan hidup mereka.', 'poster': 'https://image.tmdb.org/t/p/original/v0k1jIpDzMRsu027j23IKTnpUXP.jpg'},
    {'judul': 'Undercover High School', 'rating': 4.0, 'genre': 'Action, Comedy, Youth', 'tahun':'2025', 'nonton_di': 'Vidio', 'sinopsis': 'Agen rahasia yang menyamar jadi siswa SMA untuk membongkar kasus kriminal besar.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/a/a6/Undercover_High_School_poster.png'},
    {'judul': 'Newtopia', 'rating': 4.5, 'genre': 'Horror, Comedy, Action', 'tahun':'2025', 'nonton_di': 'Viu', 'sinopsis': 'Komedi horor tentang sekelompok orang yang bertahan hidup dari serangan zombie di kota.', 'poster': 'https://image.tmdb.org/t/p/original/cIC36RA59lg9ruYtPc7UA3f72yy.jpg'},
    {'judul': 'The Potato Lab', 'rating': 4.0, 'genre': 'Comedy, Romance, Office', 'tahun':'2025', 'nonton_di': 'Netflix', 'sinopsis': 'Kejadian lucu dan tak terduga yang terjadi di sebuah pusat penelitian laboratorium unik.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/f/f7/The_Potato_Lab_poster.png'},
    {'judul': 'My Dearest Nemesis', 'rating': 4.4, 'genre': 'Romance, Comedy, Drama', 'tahun':'2025', 'nonton_di': 'Viu', 'sinopsis': 'Dua orang yang saling bermusuhan dipaksa bekerja sama dalam situasi yang sangat rumit.', 'poster': 'https://image.tmdb.org/t/p/original/zrWfpDuDzlKchEu9FPU4gHGjPo0.jpg'},
    {'judul': 'Love Your Enemy', 'rating': 4.9, 'genre': 'Romance, Drama, Comedy', 'tahun':'2024', 'nonton_di': 'Disney+ Hotstar', 'sinopsis': 'Kisah cinta rumit antara dua orang yang keluarganya telah bermusuhan selama tiga generasi.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/5/5b/Love_Your_Enemy_poster.png'},
    {'judul': 'When Life Gives You Tangerines', 'rating': 5.0, 'genre': 'Life, Romance, Period Drama', 'tahun':'2025', 'nonton_di': 'Netflix', 'sinopsis': 'Perjalanan hidup penuh emosi di Pulau Jeju tentang mimpi, harapan, dan kasih sayang.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/e/e8/When_Life_Gives_You_Tangerines_poster.png'},
    {'judul': 'The First Responders 1&2', 'rating': 5.0, 'genre': 'Action, Crime, Thriller', 'tahun':'2022', 'nonton_di': 'Disney+ Hotstar', 'sinopsis': 'Kerja sama hebat antara polisi dan pemadam kebakaran dalam memecahkan kasus berbahaya.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/6/60/The_First_Responders.jpg'},
    {'judul': 'The Haunted Palace', 'rating': 4.4, 'genre': 'Historical, Horror, Mystery', 'tahun':'2025', 'nonton_di': 'Netflix, Viu', 'sinopsis': 'Misteri supranatural di istana kerajaan yang melibatkan kekuatan gelap dan dunia hantu.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/5/5b/Haunted_Palace_poster.png'},
    {'judul': 'Perfect Marriage Revenge', 'rating': 5.0, 'genre': 'Romance, Revenge, Fantasy', 'tahun':'2023', 'nonton_di': 'Viu, Vidio', 'sinopsis': 'Aksi balas dendam seorang wanita melalui pernikahan kontrak dengan pria kaya raya.', 'poster': 'https://image.tmdb.org/t/p/original/5iqVjyWAfXAFMim0Fi5QS6jUNPq.jpg'},
    {'judul': 'Blue Birthday', 'rating': 4.4, 'genre': 'Thriller, Romance, Fantasy', 'tahun':'2021', 'nonton_di': 'WeTV', 'sinopsis': 'Misteri perjalanan waktu melalui foto-foto lama untuk menyelamatkan cinta masa lalu.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/0/09/Blue_Birthday.jpg'},
    {'judul': 'Our Unwritten Seoul', 'rating': 5.0, 'genre': 'Youth, Romance, Life', 'tahun':'2025', 'nonton_di': 'Viu, Netflix', 'sinopsis': 'Kisah romansa dan persahabatan anak muda yang berjuang mengejar mimpi di kota Seoul.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/c/c3/Poster_Our_Unwritten_Seoul.jpg'},
    {'judul': 'You Drive Me Crazy', 'rating': 4.2, 'genre': 'Romance, Friends to Lovers', 'tahun':'2018', 'nonton_di': 'Netflix, Viu', 'sinopsis': 'Dua sahabat karib yang hubungannya berubah setelah sebuah kejadian tak terduga.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/a/a4/You_Drive_Me_Crazy.jpg'},
    {'judul': 'Good Boy', 'rating': 4.5, 'genre': 'Action, Crime, Comedy', 'tahun':'2025', 'nonton_di': 'Disney+ Hotstar', 'sinopsis': 'Mantan atlet yang beralih profesi menjadi polisi detektif untuk memburu para penjahat.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/3/3d/Good_Boy_%28tv_series%29-poster.png'},
    {'judul': 'Salon de Holmes', 'rating': 5.0, 'genre': 'Mystery, Comedy, Life', 'tahun':'2025', 'nonton_di': 'Netflix', 'sinopsis': 'Ibu-ibu pelanggan salon yang mendadak jadi detektif handal untuk memecahkan teka-teki.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/8/87/Salon_de_Holmes_poster.png'},
    {'judul': 'The Story of Park\'s Marriage Contract', 'rating': 4.4, 'genre': 'Historical, Romance, Comedy', 'tahun':'2023', 'nonton_di': 'Viu', 'sinopsis': 'Wanita era Joseon yang terlempar ke masa depan dan terlibat pernikahan kontrak modern.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/0/03/The_Story_of_Park%27s_Marriage_Contract.png'},
    {'judul': 'Head Over Heels', 'rating': 5.0, 'genre': 'Youth, Fantasy, Romance', 'tahun':'2025', 'nonton_di': 'Netflix', 'sinopsis': 'Kisah remaja yang berurusan dengan dunia supranatural dan takdir cinta yang unik.', 'poster': 'https://upload.wikimedia.org/wikipedia/id/e/ea/Head_Over_Heels_poster.png'},
    {'judul': 'Descendants of the Sun', 'rating': 4.9, 'genre': 'Romance, Action, Melodrama', 'tahun': '2016', 'nonton_di': 'Netflix, Viu, Vidio', 'sinopsis': 'Kisah cinta antara seorang kapten pasukan khusus tentara Korea dan seorang dokter relawan.', 'poster': 'https://thfvnext.bing.com/th/id/OIP.Bfp4nOzgKe2zqSCHgIavHAAAAA?cb=thfvnextfalcon&rs=1&pid=ImgDetMain&o=7&rm=3'},
    {'judul': 'W: Two Worlds Apart', 'rating': 4.7, 'genre': 'Fantasy, Thriller, Romance', 'tahun': '2016', 'nonton_di': 'Viu, Netflix, Vidio', 'sinopsis': 'Kisah cinta beda dimensi antara seorang dokter bedah di dunia nyata dengan karakter utama komik webtoon.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/9/9f/W_(%EB%8D%94%EB%B8%94%EC%9C%A0)_-_poster.jpg'},
    {'judul': 'Weightlifting Fairy Kim Bok-joo', 'rating': 4.8, 'genre': 'Comedy, Romance, Youth, Sports', 'tahun': '2016', 'nonton_di': 'Viu, Netflix, Vidio', 'sinopsis': 'Romansa dan perjuangan para atlet kuliah mengejar mimpi dan cinta.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/b/bd/Weightlifting_Fairy_Kim_Bok_Joo_Poster.jpg'},
    {'judul': 'While You Were Sleeping', 'rating': 4.8, 'genre': 'Romance, Fantasy, Legal', 'tahun': '2017', 'nonton_di': 'Viu, Netflix, Indosiar', 'sinopsis': 'Tiga orang yang bisa melihat kejadian buruk di masa depan melalui mimpi bekerja sama mencegahnya.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/8/86/While_You_Were_Sleeping_%282017_TV_series%29.jpg'},
    {'judul': 'Soundtrack #1', 'rating': 4.7, 'genre': 'Romance, Music', 'tahun': '2022', 'nonton_di': 'Disney+', 'sinopsis': 'Dua sahabat lama terpaksa tinggal bersama, membuat batasan persahabatan dan cinta perlahan kabur.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/4/40/Soundtrack_1_%282022_TV_series%29.jpg'},
    {'judul': 'Crash Landing on You', 'rating': 4.9, 'genre': 'Romance, Comedy, Drama', 'tahun': '2019', 'nonton_di': 'Netflix', 'sinopsis': 'Pewaris kaya Korsel tak sengaja mendarat di Korut dan diselamatkan perwira militer.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/5/5e/Crash_Landing_on_You_poster.png'},
    {'judul': 'Fight for My Way', 'rating': 4.8, 'genre': 'Comedy, Romance, Sports', 'tahun': '2017', 'nonton_di': 'Netflix, Viu, Vidio', 'sinopsis': 'Perjuangan empat sahabat tanpa latar belakang istimewa mengejar impian karier dan cinta.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/d/d4/Fight_For_My_Way_Poster.jpg'},
    {'judul': 'Love All Play', 'rating': 4.6, 'genre': 'Romance, Sports, Drama', 'tahun': '2022', 'nonton_di': 'Disney+', 'sinopsis': 'Romansa dan gairah yang tumbuh di antara tim bulu tangkis ganda campuran profesional.', 'poster': 'https://media.themoviedb.org/t/p/w440_and_h660_face/z2NBSbZa9BYUEpQexn1SIIVF8zx.jpg'},
    {'judul': 'Our Universe', 'rating': 4.5, 'genre': 'Youth, Drama, Romance', 'tahun': '2025', 'nonton_di': 'Viu, iQIYI', 'sinopsis': 'Kisah emosional sekelompok anak muda dalam menghadapi misteri kehidupan.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/a/ae/Our_Universe_%28South_Korean_TV_series%29_poster.png'},
    {'judul': 'Extraordinary Attorney Woo', 'rating': 4.9, 'genre': 'Legal, Life, Drama', 'tahun': '2022', 'nonton_di': 'Netflix', 'sinopsis': 'Pengacara magang jenius dengan spektrum autisme memecahkan berbagai kasus hukum dengan unik.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/9/9d/Strange_Lawyer_Woo_Young-woo.png'},
    {'judul': 'Hotel Del Luna', 'rating': 4.8, 'genre': 'Fantasy, Romance, Mystery', 'tahun': '2019', 'nonton_di': 'Viu, Netflix, Vidio', 'sinopsis': 'Seorang manusia menjadi manajer di hotel mistis khusus hantu milik wanita terkutuk.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/0/00/Hotel_Del_Luna.jpg'},
    {'judul': 'Vincenzo', 'rating': 4.8, 'genre': 'Crime, Dark Comedy, Action', 'tahun': '2021', 'nonton_di': 'Netflix', 'sinopsis': 'Pengacara mafia Korea-Italia pulang kampung dan terlibat perang melawan konglomerat korup.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/5/5b/Vincenzo_TV_series.jpg'},
    {'judul': 'Vagabond', 'rating': 4.8, 'genre': 'Action, Thriller, Crime', 'tahun': '2019', 'nonton_di': 'Netflix', 'sinopsis': 'Seorang stuntman menyelidiki kecelakaan pesawat dan mengungkap konspirasi korupsi tingkat tinggi.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/5/51/Vagabond_2019.jpg'},
    {'judul': 'A Shop for Killers', 'rating': 4.8, 'genre': 'Action, Thriller', 'tahun': '2024', 'nonton_di': 'Disney+', 'sinopsis': 'Mahasiswi menjadi target pembunuh bayaran setelah mewarisi pusat perbelanjaan senjata rahasia.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/7/76/A_Shop_for_Killers.png'},
    {'judul': 'Flower of Evil', 'rating': 4.9, 'genre': 'Thriller, Mystery, Psychological', 'tahun': '2020', 'nonton_di': 'Viu, Netflix, Vidio', 'sinopsis': 'Detektif wanita mencurigai suaminya menyembunyikan identitas kelam sebagai pembunuh.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/f/f1/Flower_of_Evil_poster.png'},
    {'judul': 'Jirisan', 'rating': 4.5, 'genre': 'Mystery, Thriller, Drama', 'tahun': '2021', 'nonton_di': 'iQIYI, Viki', 'sinopsis': 'Para penjaga taman nasional mengungkap misteri pembunuhan berantai di Gunung Jiri.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/1/16/Jirisan_%28TV_series%29.jpg'},
    {'judul': 'Big Mouth', 'rating': 4.6, 'genre': 'Noir, Legal, Thriller', 'tahun': '2022', 'nonton_di': 'Disney+', 'sinopsis': 'Pengacara kelas bawah terjebak kasus besar dan dituduh sebagai penjahat jenius misterius.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/b/bb/Big_Mouth_%28South_Korean_TV_series%29.jpg'},
    {'judul': 'Sweet Home', 'rating': 4.7, 'genre': 'Horror, Sci-Fi, Action', 'tahun': '2020', 'nonton_di': 'Netflix', 'sinopsis': 'Penghuni apartemen bertahan hidup dari serangan manusia yang berubah menjadi monster.', 'poster': 'https://media.themoviedb.org/t/p/w440_and_h660_face/zcugNxDg59YwIf3dUHsrHmO7pc1.jpg'},
    {'judul': 'The Silent Sea', 'rating': 4.6, 'genre': 'Sci-Fi, Mystery, Thriller', 'tahun': '2021', 'nonton_di': 'Netflix', 'sinopsis': 'Tim penjelajah dikirim ke stasiun bulan terbengkalai untuk mengambil sampel rahasia.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/f/f8/The_Silent_Sea_TV_series.jpg'},
    {'judul': 'Racket Boys', 'rating': 4.8, 'genre': 'Sports, Comedy, Youth', 'tahun': '2021', 'nonton_di': 'Netflix, SBS VOD', 'sinopsis': 'Perjuangan klub bulu tangkis sekolah desa terpencil untuk bangkit memenangkan kompetisi.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/4/42/Racket_Boys.jpg'},
    {'judul': 'Prison Playbook', 'rating': 4.9, 'genre': 'Comedy, Life, Drama', 'tahun': '2017', 'nonton_di': 'Netflix, Viu', 'sinopsis': 'Atlet bisbol terkenal dipenjara dan beradaptasi dengan kehidupan di balik jeruji besi.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/a/a6/Wise_Prison_Life-poster.jpg'},
    {'judul': 'Money Heist: Korea - Joint Economic Area', 'rating': 4.6, 'genre': 'Action, Crime, Thriller', 'tahun': '2022', 'nonton_di': 'Netflix', 'sinopsis': 'Sekelompok pencuri melakukan perampokan besar-besaran di gedung percetakan uang semenanjung Korea.', 'poster': 'https://media.themoviedb.org/t/p/w440_and_h660_face/mbsRGqJtdKcVbjQxkrfzKCAkYoU.jpg'},
    {'judul': 'Reply 1988', 'rating': 5.0, 'genre': 'Comedy, Family, Romance', 'tahun': '2015', 'nonton_di': 'Viu, Netflix, Vidio', 'sinopsis': 'Kehidupan lima keluarga dan remaja yang tumbuh bersama di lingkungan Ssangmun-dong.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/d/d8/TVN%27s_Reply_1988_%28%EC%9D%91%EB%8B%B5%ED%95%98%EB%9D%BC_1988%29_poster.jpg'},
    {'judul': 'Rookie Cops', 'rating': 4.6, 'genre': 'Youth, Romance, Legal', 'tahun': '2022', 'nonton_di': 'Disney+', 'sinopsis': 'Kisah semangat, cinta, dan tantangan sekelompok mahasiswa baru di Universitas Polisi.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/f/f2/Rookies_South_Korean_TV_series.jpg'},
    {'judul': 'The Uncanny Counter', 'rating': 4.8, 'genre': 'Action, Fantasy, Mystery', 'tahun': '2020', 'nonton_di': 'Netflix, tvN VOD', 'sinopsis': 'Karyawan kedai mi berkekuatan super memburu roh jahat yang menguasai manusia.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/8/85/The_Uncanny_Counter_2.jpg'},
    {'judul': 'Strong Woman Do Bong-soon', 'rating': 4.8, 'genre': 'Comedy, Romance, Fantasy', 'tahun': '2017', 'nonton_di': 'Netflix, Viu, Vidio', 'sinopsis': 'Wanita berkekuatan super direkrut menjadi pengawal pribadi CEO perusahaan game.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/2/28/StrongWomanDoBong-soon_%28Main_poster%29.jpg'},
    {'judul': 'Bring It On, Ghost', 'rating': 4.6, 'genre': 'Comedy, Horror, Romance', 'tahun': '2016', 'nonton_di': 'Netflix, Viu, Vidio', 'sinopsis': 'Pengusir setan bekerja sama dengan hantu siswi SMA untuk mengungkap masa lalu mereka.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/7/72/Hey_Ghost%2C_Let%27s_Fight_-_Poster.jpg'},
    {'judul': 'Spring Fever', 'rating': 4.5, 'genre': 'Romance, Drama', 'tahun': '2025', 'nonton_di': 'Viu, iQIYI', 'sinopsis': 'Romansa hangat yang bersemi di antara dua orang yang mencoba menyembuhkan luka hati.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/b/b9/Spring_Fever_poster.png'},
    {'judul': 'Can This Love Be Translated?', 'rating': 4.7, 'genre': 'Romance, Comedy, Life', 'tahun': '2025', 'nonton_di': 'Netflix', 'sinopsis': 'Komedi romantis antara penerjemah multibahasa dan aktris global terkenal.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/1/1d/Can_This_Love_Be_Translated%3F_Poster.png'},
    {'judul': 'Boyfriend on Demand', 'rating': 4.4, 'genre': 'Romance, Drama, Comedy', 'tahun': '2025', 'nonton_di': 'Viu, WeTV', 'sinopsis': 'Dinamika hubungan cinta unik yang berawal dari layanan jasa pacar sewaan.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/0/0f/Boyfriend_on_Demand_poster.png'},
    {'judul': 'The Winning Try', 'rating': 4.6, 'genre': 'Sports, Youth, Drama', 'tahun': '2025', 'nonton_di': 'Disney+, Wavve', 'sinopsis': 'Perjuangan emosional tim olahraga yang bertekad bangkit demi kemenangan terakhir.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/4/49/Try-_A_Miracle_in_Us_poster.png'},
    {'judul': '18 Again', 'rating': 4.9, 'genre': 'Fantasy, Drama, Comedy', 'tahun': '2020', 'nonton_di': 'Netflix, Viu, Vidio', 'sinopsis': 'Pria paruh baya di ambang perceraian mendadak kembali ke tubuh usia 18 tahun.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/b/ba/18_Again_2020.jpg'},
    {'judul': 'True Beauty', 'rating': 4.8, 'genre': 'Romance, Comedy, Youth', 'tahun': '2020', 'nonton_di': 'Viu, Netflix, Vidio', 'sinopsis': 'Siswi SMA mengatasi ketidakpercayaandirinya dengan menguasai seni riasan wajah.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/7/76/True_Beauty_TV_series_poster.jpg'},
    {'judul': 'The Golden Spoon', 'rating': 4.7, 'genre': 'Fantasy, Psychological, Drama', 'tahun': '2022', 'nonton_di': 'Disney+', 'sinopsis': 'Siswa miskin menggunakan sendok emas ajaib untuk menukar nasib dengan temannya yang kaya.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/9/9f/Golden_Spoon.jpg'},
    {'judul': 'Squid Game', 'rating': 4.8, 'genre': 'Thriller, Survival, Drama', 'tahun': '2021', 'nonton_di': 'Netflix', 'sinopsis': 'Ratusan pemain terlilit utang bertaruh nyawa dalam permainan anak-anak demi hadiah besar.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/7/7b/Squid_Game_season_1_poster.png'},
    {'judul': 'The Glory', 'rating': 4.9, 'genre': 'Thriller, Melodrama, Crime', 'tahun': '2022', 'nonton_di': 'Netflix', 'sinopsis': 'Wanita merencanakan balas dendam rumit terhadap orang-orang yang merundungnya saat sekolah.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/7/79/The_Glory_TV_series.jpg'},
    {'judul': 'The Sound of Magic', 'rating': 4.6, 'genre': 'Musical, Fantasy, Drama', 'tahun': '2022', 'nonton_di': 'Netflix', 'sinopsis': 'Pesulap misterius di taman hiburan terbengkalai menghadirkan keajaiban bagi siswi yang kehilangan mimpi.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/7/74/The_Sound_of_Magic.jpg'},
    {'judul': 'Snowdrop', 'rating': 4.7, 'genre': 'Romance, Melodrama, Political', 'tahun': '2021', 'nonton_di': 'Disney+', 'sinopsis': 'Kisah cinta tragis antara agen rahasia dan mahasiswi di tengah gerakan demokrasi Seoul 1987.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/1/1d/Snowdrop_TV_series.jpg'},
    {'judul': 'Who Are You: School 2015', 'rating': 4.7, 'genre': 'Mystery, Youth, Drama, Romance', 'tahun': '2015', 'nonton_di': 'Viu, Netflix, Vidio', 'sinopsis': 'Anak kembar yang terpisah bertukar nasib akibat amnesia dan mengungkap perundungan sekolah.', 'poster': 'https://upload.wikimedia.org/wikipedia/en/5/5b/School_2015_poster.jpg'},
    {'judul': 'School 2017', 'rating': 4.6, 'genre': 'Youth, Comedy, Romance, Mystery', 'tahun': '2017', 'nonton_di': 'Viu, Netflix, Vidio', 'sinopsis': 'Siswa SMA menghadapi tekanan sistem sekolah dan mengungkap identitas murid pembuat onar misterius.', 'poster': 'https://media.themoviedb.org/t/p/w440_and_h660_face/1YRwqCt5TSmD2Kj5HThot2FzCCm.jpg'}
]

# OTOMATIS GENERATE DATABASE & MIGRASI DATA CHANSSA JIKA MASIH KOSONG
with app.app_context():
    db.create_all()
    if Drama.query.count() == 0:
        for d in DATA_MENTAH_CHANSSA:
            baru = Drama(
                judul=d['judul'], 
                rating=d['rating'], 
                genre=d['genre'], 
                tahun=d['tahun'], 
                nonton_di=d['nonton_di'], 
                sinopsis=d['sinopsis'], 
                poster=d['poster'], 
                ditambahkan_by='Chanssa'
            )
            db.session.add(baru)
        db.session.commit()

# ================= ROUTES / HALAMAN WEB =================

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/explore')
def explore():
    genre_dipilih = request.args.get('genre')
    semua_komen = Comment.query.all()
    
    # Membaca data drakor langsung dari database, bukan array hardcode lagi!
    if genre_dipilih:
        dramas = Drama.query.filter(Drama.genre.like(f"%{genre_dipilih}%")).all()
    else:
        dramas = Drama.query.all()

    koleksi_tampil = []
    for d in dramas:
        # Pecah teks genre "Action, Romance" menjadi array ['Action', 'Romance'] agar aman dibaca loop HTML-mu
        genre_list = [g.strip() for g in d.genre.split(',')]
        
        koleksi_tampil.append({
            'id': d.id,
            'judul': d.judul,
            'rating': d.rating,
            'genre': genre_list,
            'tahun': d.tahun,
            'nonton_di': d.nonton_di,
            'sinopsis': d.sinopsis,
            'poster': d.poster,
            'ditambahkan_oleh': d.ditambahkan_by,
            'komentar': [k.isi for k in semua_komen if k.drakor_id == d.id]
        })
        
    return render_template('index.html', koleksi=koleksi_tampil, genre_aktif=genre_dipilih)



@app.route('/rekomendasi_user', methods=['POST'])
def rekomendasi_user():
    nama = request.form.get('nama_rekomendator', 'Chingu').strip()
    judul = request.form.get('judul_drakor_baru')
    genres = request.form.getlist('genre_baru')
    tahun = request.form.get('tahun_baru', '2026')
    sinopsis = request.form.get('sinopsis_baru', 'Belum ada sinopsis.')
    poster = request.form.get('poster_baru') or 'https://upload.wikimedia.org/wikipedia/commons/e/e0/Placeholder_LC_a.svg'
    nonton = request.form.get('nonton_baru', '-')
    
    # AMBIL INPUT RATING BARU DI SINI (Default 0.0 jika kosong)
    rating_input = request.form.get('rating_baru', '0.0')

    if judul:
        genre_string = ", ".join(genres) if genres else "General"
        
        try:
            # Konversi string rating dari form menjadi float (desimal) agar sesuai database
            rating_float = float(rating_input)
        except ValueError:
            rating_float = 0.0

        try:
            baru = Drama(
                judul=judul, 
                rating=rating_float, # Sekarang rating sudah dinamis sesuai input!
                genre=genre_string, 
                tahun=str(tahun), 
                nonton_di=nonton, 
                sinopsis=sinopsis, 
                poster=poster, 
                ditambahkan_by=nama
            )
            db.session.add(baru)
            db.session.commit()
        except Exception as e:
            print(f"Gagal menyimpan ke database: {e}")
            db.session.rollback()

    return redirect('/explore')



@app.route('/hapus_drama/<int:drama_id>', methods=['POST'])
def hapus_drama(drama_id):
    drama_yang_dihapus = Drama.query.get_or_404(drama_id)
    
    # 🔒 PROTEKSI ADMIN: Jika ditambahkan oleh Chanssa, dilarang keras untuk dihapus!
    if drama_yang_dihapus.ditambahkan_by == 'Chanssa':
        print(f"-> DITOLAK: Drakor '{drama_yang_dihapus.judul}' adalah aset Admin (Chanssa) dan tidak boleh dihapus!")
        return redirect('/explore') # Langsung ditendang balik ke halaman explore tanpa menghapus apa-apa
        
    try:
        # Jika lolos (berarti drakor ini ditambahkan oleh User biasa), maka boleh dihapus
        Comment.query.filter_by(drakor_id=drama_id).delete()
        db.session.delete(drama_yang_dihapus)
        db.session.commit()
        print(f"-> BERHASIL: Drakor '{drama_yang_dihapus.judul}' milik user telah dihapus.")
    except Exception as e:
        print(f"Gagal menghapus drakor: {e}")
        db.session.rollback()
        
    return redirect('/explore')

@app.route('/tambah_komentar/<int:drakor_id>', methods=['POST'])
def tambah_komentar(drakor_id):
    nama_komentator = request.form.get('nama_komentator', 'Chingu').strip()
    isi = request.form.get('isi_komentar')
    
    if isi:
        # Kita format isinya menjadi "Nama: Komentar" agar publik tahu siapa penulisnya
        komentar_lengkap = f"{nama_komentator}: {isi}"
        baru = Comment(drakor_id=drakor_id, isi=komentar_lengkap)
        db.session.add(baru)
        db.session.commit()
    return redirect(url_for('explore'))

@app.route('/add_to_watchlist', methods=['POST'])
def add_to_watchlist():
    nama = request.form.get('nama_user').strip().lower()
    judul = request.form.get('judul_drakor')
    
    if nama and judul:
        baru = Watchlist(nama_user=nama, judul_drakor=judul)
        db.session.add(baru)
        db.session.commit()
        return redirect(url_for('view_watchlist', nama=nama))
    return redirect(url_for('explore'))

@app.route('/watchlist/<nama>')
def view_watchlist(nama):
    nama_clean = nama.lower()
    list_nonton = Watchlist.query.filter_by(nama_user=nama_clean).all()
    return render_template('watchlist.html', nama=nama, list_nonton=list_nonton)

@app.route('/remove_from_watchlist', methods=['POST'])
def remove_from_watchlist():
    nama = request.form.get('nama_user').strip().lower()
    judul = request.form.get('judul_drakor')
    
    if nama and judul:
        item_hapus = Watchlist.query.filter_by(nama_user=nama, judul_drakor=judul).first()
        if item_hapus:
            db.session.delete(item_hapus)
            db.session.commit()
        return redirect(url_for('view_watchlist', nama=nama))
    return redirect(url_for('explore'))

if __name__ == '__main__':
    app.run(debug=True)