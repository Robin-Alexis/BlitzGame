// Allège un fichier de Roblox Studio (.rbxl) sans rien y changer : rojo range ses morceaux en LZ4, on les range en zstd, que
// Studio lit aussi et qui serre mieux nos textes. GitHub refuse un fichier de plus de 100 Mo.
// Lancer : node jeu/alleger.mjs jeu/construction/Pagaille.rbxl jeu/Pagaille.rbxl
import { readFileSync, writeFileSync } from "node:fs";
import { constants, zstdCompressSync, zstdDecompressSync } from "node:zlib";

const ENTETE = 32; // octets avant le premier morceau
const ZSTD = 0xfd2fb528; // les quatre premiers octets d'un morceau en zstd
const NIVEAU = 9; // plus haut : trois fois plus long pour presque rien

function lz4(source, taille) {
	const sortie = Buffer.allocUnsafe(taille);
	let i = 0;
	let o = 0;
	const longueur = (n) => {
		if (n === 15) {
			let suite;
			do {
				suite = source[i++];
				n += suite;
			} while (suite === 255);
		}
		return n;
	};
	while (i < source.length) {
		const jeton = source[i++];
		const n = longueur(jeton >> 4);
		source.copy(sortie, o, i, i + n);
		i += n;
		o += n;
		if (i >= source.length) break; // le dernier bout n'a pas de rappel
		const recul = source.readUInt16LE(i);
		i += 2;
		const fin = o + longueur(jeton & 15) + 4;
		if (recul >= fin - o) {
			sortie.copyWithin(o, o - recul, fin - recul);
			o = fin;
		} else {
			while (o < fin) {
				sortie[o] = sortie[o - recul];
				o++;
			}
		}
	}
	if (o !== taille) throw new Error(`Morceau abîmé : ${o} octets au lieu de ${taille}`);
	return sortie;
}

function ouvrir(donnees, taille) {
	return donnees.readUInt32LE(0) === ZSTD ? zstdDecompressSync(donnees) : lz4(donnees, taille);
}

const [entree, sortie] = process.argv.slice(2);
const fichier = readFileSync(entree);
if (fichier.toString("latin1", 0, 8) !== "<roblox!") throw new Error(`${entree} n'est pas un .rbxl`);
const morceaux = [fichier.subarray(0, ENTETE)];
for (let k = ENTETE; k < fichier.length; ) {
	const tete = Buffer.from(fichier.subarray(k, k + 16)); // nom, taille serrée, taille ouverte, réserve
	const [serree, ouverte] = [tete.readUInt32LE(4), tete.readUInt32LE(8)];
	const donnees = fichier.subarray(k + 16, k + 16 + (serree || ouverte));
	k += 16 + donnees.length;
	if (serree === 0) {
		morceaux.push(tete, donnees); // pas compressé : la fin du fichier doit rester ainsi
		continue;
	}
	const contenu = ouvrir(donnees, ouverte);
	const neuf = zstdCompressSync(contenu, { params: { [constants.ZSTD_c_compressionLevel]: NIVEAU } });
	if (!zstdDecompressSync(neuf).equals(contenu)) throw new Error("La relecture ne rend pas le même contenu");
	tete.writeUInt32LE(neuf.length, 4);
	morceaux.push(tete, neuf);
}
const resultat = Buffer.concat(morceaux);
writeFileSync(sortie, resultat);
const mo = (n) => (n / 1e6).toFixed(1).replace(".", ",");
console.log(`${mo(fichier.length)} Mo -> ${mo(resultat.length)} Mo`);
