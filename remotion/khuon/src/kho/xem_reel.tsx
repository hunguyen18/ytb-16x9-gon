// REEL MẪU từng phong cách (02/12) — dựng lại TRÌNH TỰ của video mẫu bằng bộ component của phong cách (nội dung về Claude),
// để so cạnh video gốc và làm ví dụ cho agent minh họa. scripts/phong_cach_reel.mjs render → E:\YTB\_he_thong\phong_cach\<tên>\reel.mp4
// Beat giả: "dc" (dem-cam) · "mk" (mau-khoi-nhip) · "st" (so-tay-ho-phach) — nen_doi khai trong beats.json của script.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { chuPC, lopNen, mau, nenChuyen } from "../lib/phong_cach";
import { kep, lx } from "../phong_cach/chung";
import { VaoRa } from "../phong_cach/chuyen_canh";
import { BangSoLieu, CauLon, ChuMontage, LuoiDanDuong, MangLuoiNut, NenMesh, NhanHaiPhan, QuaCauCham, TheThongBao, ThanhGo, VienThuoc, VongGon } from "../phong_cach/dem_cam";
import { ChuDoiNet, ChuLatKieu, ChuNoiKhoi, CotDem, DuongHam, DuongLoXo, GiayHoSo, LuoiChamGon, MotChuMotNhip, ThanhKyNang } from "../phong_cach/mau_khoi";
import { CauHoiGo, DayNoi, DongHo, HopBoNho, NhanChuong, NhomPill, SoLonNhan, ThanhSoSanh, ThanhTienDo, TieuDeNghieng } from "../phong_cach/so_tay";
import { SoLan } from "../phong_cach/chung";

const Nen: React.FC<{ id: string; f: number }> = ({ id, f }) => {
  const n = lopNen(id, f, "#000");
  return (
    <>
      <AbsoluteFill style={{ background: n.duoi }} />
      {n.tren && <AbsoluteFill style={nenChuyen(n as Required<typeof n>)} />}
    </>
  );
};

const Cham: React.FC<{ c: string; s?: number }> = ({ c, s = 28 }) => (
  <span style={{ display: "inline-block", width: s, height: s, borderRadius: "50%", border: `${s * 0.18}px solid ${c}`, boxSizing: "border-box" }} />
);

const ReelDemCam: React.FC = () => {
  const f = useCurrentFrame(), id = "dc";
  const C = mau(id, f);
  const thuNho = lx(f, 74, 16);
  return (
    <AbsoluteFill style={{ color: mau(id, f).text, fontFamily: chuPC(id).sans }}>
      <Nen id={id} f={f} />
      <VaoRa f={f} ra={{ kieu: "vet", t0: 34, mau: C.clay }}>
        <LuoiDanDuong f={f} id={id} />
        <NhanHaiPhan f={f} id={id} a="đường dẫn của bạn" b="đang chạy" y={380} />
        <ThanhGo f={f} id={id} t0={4} chu="https://claude.ai/project/ra-mat-mua-he?nguon=youtube&chien-dich=thang-12" sang="claude.ai" />
      </VaoRa>
      <VaoRa f={f} vao={{ kieu: "loe", t0: 46 }} ra={{ kieu: "hoa-tan", t0: 140 }}>
        <VongGon f={f} id={id} t0={70} y={540} />
        <QuaCauCham f={f} id={id} t0={76} />
        <VienThuoc f={f} id={id} t0={48} chu="claude.ai/" nhan="du-an" icon={<Cham c={C.text} s={interpolate(thuNho, [0, 1], [56, 30])} />}
          co={interpolate(thuNho, [0, 1], [76, 40])} y={interpolate(thuNho, [0, 1], [540, 120])} hao={1 - thuNho * 0.7} />
        <NhanHaiPhan f={f} id={id} t0={90} a="lượt mở" b="trực tiếp" y={250} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", opacity: lx(f, 90, 8) }}>
          <SoLan f={f} t0={90} dai={60} tu={560000} den={1284093} co={150} mau={C.text} />
        </div>
      </VaoRa>
      <VaoRa f={f} vao={{ kieu: "nghieng", t0: 150 }} ra={{ kieu: "hoa-tan", t0: 240 }}>
        <BangSoLieu f={f} id={id} t0={154} tieuDe="claude.ai · 30 ngày qua" chon={f < 196 ? 0 : 1} tVe={162}
          o={[{ nhan: "Lượt mở", so: 1284093 }, { nhan: "Đăng ký", so: 48210 }, { nhan: "Doanh thu", so: 392840, truoc: "$" }]}
          duLieu={[3, 4, 3.5, 5, 4.6, 6, 7, 6.4, 8, 9.5, 9, 11, 12.5, 12, 14]} mauDuong={f < 196 ? C.nhan2 : C.nhan3} x={f < 200 ? 960 : interpolate(f, [200, 214], [960, 760], kep)} />
        <TheThongBao f={f} id={id} t0={206} x={1240} y={430} w={520}
          ds={[{ chu: "Khách mới đăng ký", phu: "vừa xong", so: "+$49" }, { chu: "Đơn hàng hoàn tất", phu: "2 phút trước", so: "+$120" }, { chu: "Gia hạn gói", phu: "5 phút trước", so: "+$99" }]} />
      </VaoRa>
      <VaoRa f={f} vao={{ kieu: "loe", t0: 248 }} ra={{ kieu: "hoa-tan", t0: 318, dai: 8 }}>
        <CauLon f={f} id={id} t0={262} truoc="Cùng lớn lên với" nhan="cộng đồng." co={104} y={70} />
        <MangLuoiNut f={f} id={id} t0={250} cy={600} tam={<Cham c="#000" s={60} />}
          nhan={[{ i: 4, chu: "+$648", t: 290 }, { i: 13, chu: "+$96", t: 296 }, { i: 22, chu: "+$310", t: 302 }]} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 960, textAlign: "center", color: C.nhan3, opacity: lx(f, 280, 10) }}>
          <SoLan f={f} t0={280} dai={40} tu={2000000} den={4164230} co={64} truoc="$" />
        </div>
      </VaoRa>
      <ChuMontage f={f} id={id} co={180} ds={[{ chu: "Liên kết ngắn.", t: 326 }, { chu: "Mã QR.", t: 340 }, { chu: "Tên miền riêng.", t: 354 }, { chu: "Tiếp thị liên kết.", t: 368 }].filter((d) => f < 384)} />
      {f >= 384 && (
        <VaoRa f={f} vao={{ kieu: "hoa-tan", t0: 392 }}>
          <NenMesh f={f} id={id} />
          <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", fontWeight: 800, fontSize: 120, color: C.text, fontFamily: chuPC(id).sans }}>
            <Cham c={C.text} s={110} /> claude
          </div>
          <CauLon f={f} id={id} t0={400} truoc="Biến lượt nhấp thành" nhan="doanh thu." gachDuoi co={92} y={520} />
        </VaoRa>
      )}
    </AbsoluteFill>
  );
};

const HINH = [
  "..######..", ".########.", "##..##..##", "##########", "##########", ".########.", "..##..##..", ".##....##.",
];
const ReelMauKhoi: React.FC = () => {
  const f = useCurrentFrame(), id = "mk";
  return (
    <AbsoluteFill style={{ color: mau(id, f).text, fontFamily: chuPC(id).sans }}>
      <Nen id={id} f={f} />
      {f < 76 && <GiayHoSo f={f} id={id} t0={4} tieuDe="HỒ SƠ" dong={[
        { chu: "KỸ NĂNG", t: 20, tick: 44 }, { chu: "KIỂU CHỮ", t: 26, tick: 50 }, { chu: "HỆ THỐNG", t: 32 }, { chu: "CHIỀU SÂU", t: 38 }, { chu: "DỮ LIỆU", t: 44 }]} />}
      <VaoRa f={f} vao={{ kieu: "hoa-tan", t0: 74, dai: 8 }} ra={{ kieu: "quet-nhoe", t0: 122 }}>
        <ThanhKyNang f={f} id={id} t0={76} tieuDe="KỸ NĂNG" phu="đo bằng lò xo" ds={[
          { ten: "nhịp", phu: "ease-out", pt: 0.9, t: 82 }, { ten: "lò xo", phu: "k = 150", pt: 0.85, t: 88 },
          { ten: "kiểu chữ", phu: "nặng ↔ nhẹ", pt: 1, t: 94 }, { ten: "chiều sâu", phu: "đùn khối", pt: 0.75, t: 100 }]} />
      </VaoRa>
      {f >= 130 && f < 196 && (f < 166
        ? <ChuDoiNet f={f} id={id} chu="KIỂU" moc={[136, 146, 156]} phu="chữ biết chuyển động" />
        : <ChuLatKieu f={f} id={id} chu="KIỂU" moc={[166, 174, 182, 190]} />)}
      <VaoRa f={f} vao={{ kieu: "mong-mat", t0: 196, x: 960, y: 540 }} ra={{ kieu: "hoa-tan", t0: 262, dai: 6 }}>
        <LuoiChamGon f={f} id={id} t0={198} hinh={HINH} tHinh={232} />
      </VaoRa>
      {f >= 268 && f < 336 && <><DuongHam f={f} id={id} t0={268} /><ChuNoiKhoi f={f} id={id} t0={290} chu="3D" /></>}
      {f >= 336 && f < 398 && (f < 372
        ? <CotDem f={f} id={id} t0={338} so={875} nhan="khung hình trong đoạn này" cot={[0.25, 0.5, 0.7, 0.92]} t={[342, 350, 358, 366]} />
        : <DuongLoXo f={f} id={id} t0={372} dai={24} nhan="lò xo, không tuyến tính" />)}
      <MotChuMotNhip f={f} id={id} ds={[{ chu: "MỖI", t: 400 }, { chu: "KHUNG", t: 412 }, { chu: "ĐÚNG", t: 424 }, { chu: "NHỊP.", t: 436 }]} />
    </AbsoluteFill>
  );
};

const ReelSoTay: React.FC = () => {
  const f = useCurrentFrame(), id = "st";
  const hx = interpolate(f, [118, 140], [960, 620], kep), hy = interpolate(f, [118, 140], [660, 600], kep);
  const doi = f >= 236;
  return (
    <AbsoluteFill style={{ color: mau(id, f).text, fontFamily: chuPC(id).sans }}>
      <Nen id={id} f={f} />
      <NhanChuong f={f} id={id} so="01" ten={f < 236 ? "hộp bộ nhớ" : f < 336 ? "ba bước" : "giới hạn"} />
      <ThanhTienDo f={f} id={id} tu={0} den={0.35} dai={450} />
      <VaoRa f={f} ra={{ kieu: "hoa-tan", t0: 110 }}><CauHoiGo f={f} id={id} t0={10} hoi="bộ nhớ ngữ cảnh là gì?" dap="Một chiếc hộp chứa mọi thứ Claude đang nhớ." x={560} y={150} /></VaoRa>
      {!doi && <HopBoNho f={f} id={id} t0={30} x={hx} y={hy} day={f < 120 ? 60 : 112} tDay={f < 120 ? 50 : 140} daiDay={f < 120 ? 50 : 60}
        nhanTrai="ngữ cảnh" nhanPhai="200K" nhanDuoi={f > 140 ? "Cửa sổ ngữ cảnh" : undefined} phuDuoi={f > 140 ? "đầy thì quên phần cũ" : undefined} />}
      <VaoRa f={f} vao={{ kieu: "day-len", t0: 122 }} ra={{ kieu: "hoa-tan", t0: 226 }}>
        <TieuDeNghieng f={f} id={id} t0={122} chu="Cửa sổ ngữ cảnh" phu="một chiếc hộp có giới hạn." y={110} />
        <SoLonNhan f={f} id={id} t0={150} den={200} dv="K" nhan="dung lượng" mo="token mỗi cuộc trò chuyện" x={1080} y={380} />
        <SoLonNhan f={f} id={id} t0={176} den={150} dv="K" nhan="đã dùng" mo="còn lại 50K" x={1080} y={620} nhanMau />
      </VaoRa>
      <VaoRa f={f} vao={{ kieu: "hoa-tan", t0: 236 }} ra={{ kieu: "hoa-tan", t0: 330 }}>
        <NhomPill f={f} id={id} ds={["đọc tệp", "ghi nhớ", "trả lời"]} chon={f < 266 ? 0 : f < 296 ? 1 : 2} y={130} t0={236} />
        <HopBoNho f={f} id={id} t0={240} x={560} y={560} w={480} h={330} cot={11} hang={7} day={40} tDay={250} nhanTrai="tệp" nhanPhai="12 MB" nhanDuoi="Tài liệu" />
        <HopBoNho f={f} id={id} t0={252} x={1360} y={560} w={480} h={330} cot={11} hang={7} day={f < 296 ? 0 : 50} tDay={296} chon={[3, 10, 17]} nhanTrai="claude" nhanPhai="nhớ" nhanDuoi="Ngữ cảnh" />
        <DayNoi f={f} id={id} t0={268} tu={[800, 520]} den={[1120, 520]} />
      </VaoRa>
      <VaoRa f={f} vao={{ kieu: "day-len", t0: 338 }}>
        <DongHo f={f} id={id} t0={344} gt={0.78} x={560} y={580} so="78%" nhan="đã dùng" />
        <ThanhSoSanh f={f} id={id} t0={364} x={1000} y={400} ds={[
          { nhan: "1 tệp", gt: 12, dv: " giây" }, { nhan: "10 tệp", gt: 45, dv: " giây", ghi: "3,7× lâu hơn", nhan_mau: true }]} />
      </VaoRa>
    </AbsoluteFill>
  );
};

export const PcReel: React.FC<{ ten: string }> = ({ ten }) =>
  ten === "dem-cam" ? <ReelDemCam /> : ten === "mau-khoi-nhip" ? <ReelMauKhoi /> : <ReelSoTay />;
