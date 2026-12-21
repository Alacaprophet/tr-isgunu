/** Date ya da "YYYY-AA-GG". Date verilirse yerel takvim günü kullanılır. */
export type Tarih = string | Date;
/** "YYYY-AA-GG" */
export type IsoGun = string;

export interface Tatil {
  tarih: IsoGun;
  ad: string;
  /** Arefe gibi öğleden sonra tatil olan günler */
  yarimGun: boolean;
}

export interface TakvimSecenekleri {
  /** 0=pazartesi ... 6=pazar. Varsayılan [5, 6] */
  haftaSonu?: number[];
  /** Yarım günler tatil sayılsın mı. Varsayılan false */
  yarimGunTatil?: boolean;
  ekTatiller?: Tarih[];
  ekIsGunleri?: Tarih[];
  /** Yerleşik tabloda olmayan yıllar: { 2028: [ramazan1, kurban1] } */
  dinBayramlari?: Record<number, [Tarih, Tarih]>;
}

export class DesteklenmeyenYil extends Error {}

export class Takvim {
  constructor(secenekler?: TakvimSecenekleri);
  tatiller(yil: number): Tatil[];
  tatilMi(tarih: Tarih): boolean;
  yarimGunMu(tarih: Tarih): boolean;
  isGunuMu(tarih: Tarih): boolean;
  isGunuEkle(tarih: Tarih, gun: number): IsoGun;
  sonrakiIsGunu(tarih: Tarih, secenekler?: { dahil?: boolean }): IsoGun;
  oncekiIsGunu(tarih: Tarih, secenekler?: { dahil?: boolean }): IsoGun;
  isGunuSay(baslangic: Tarih, bitis: Tarih): number;
  isGunleri(baslangic: Tarih, bitis: Tarih): IsoGun[];
}

export function resmiTatiller(yil: number, dinBayramlari?: Record<number, [Tarih, Tarih]>): Tatil[];
export function tatilMi(tarih: Tarih): boolean;
export function isGunuMu(tarih: Tarih): boolean;
export function isGunuEkle(tarih: Tarih, gun: number): IsoGun;
export function isGunuSay(baslangic: Tarih, bitis: Tarih): number;
export function sonrakiIsGunu(tarih: Tarih, secenekler?: { dahil?: boolean }): IsoGun;
export function oncekiIsGunu(tarih: Tarih, secenekler?: { dahil?: boolean }): IsoGun;
export const ILK_YIL: number;
export const SON_YIL: number;
export const DINI_BAYRAMLAR: Readonly<Record<number, readonly [IsoGun, IsoGun]>>;
