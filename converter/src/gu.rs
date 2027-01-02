//! Writes GU's archives: model, material, textures and the chain of a hanging piece.
use crate::glb::Image;
use anyhow::{Context, Result, ensure};
use glam::{Mat4, Vec2, Vec3};
use mhgu_resource::{
    arc::{self, Asset},
    model::{Bone, MeshGroup, SkinLayers, Vertex, encode_layered_skin},
    mrl::{
        self, SkinBlend,
        animation::{self, Animation, Interpolation, Track, UvSet},
    },
    tex,
};
use std::{
    collections::BTreeMap,
    fs,
    path::{Path, PathBuf},
};

pub struct Mesh {
    /// 0: always shown. GU shows the others with a bowgun's long barrel (1) and its silencer or shield (2).
    pub group: u8,
    pub vertices: Vec<Vertex>,
    /// Three for each triangle.
    pub indices: Vec<u16>,
    /// `None`: the hunter's bare skin, the game's own texture, which GU tints with the hunter's skin colour.
    pub image: Option<usize>,
    pub cutout: bool,
}

/// Hair, a cape or a skirt: joints that swing from one of the hunter's. The last is only the tip.
pub struct Hanging {
    pub from: u8,
    pub at: Vec<Vec3>,
}

/// A model in GU's space, in centimetres.
pub struct Raw {
    /// GU's joints of a weapon: number and where it rests.
    pub parts: Vec<(u8, Vec3)>,
    /// Hanging pieces of an armour. Their joints are numbered from 20, one piece after the other.
    pub hanging: Vec<Hanging>,
    /// A joint of a weapon that follows another instead of the grip: both numbers.
    pub hung: Option<(u8, u8)>,
    /// A weapon that keeps Frontier's own joints instead of `parts`: parent, place from it and rest place.
    pub own: Vec<(Option<u8>, Mat4, Mat4)>,
    pub meshes: Vec<Mesh>,
    pub images: Vec<Image>,
}

pub fn vertex(position: Vec3, normal: Vec3, uv: Vec2, bones: [u8; 4], weights: [f32; 4]) -> Vertex {
    let normal = normal.normalize_or_zero();
    Vertex {
        position,
        normal,
        uv,
        tangent: Vec3::ZERO,
        bitangent: Vec3::ZERO,
        bones,
        weights,
    }
}

/// The player's own game.
pub struct Game {
    root: PathBuf,
    skin: Vec<u8>,
    unlit: Vec<u8>,
}

impl Game {
    pub fn open(root: &Path) -> Result<Self> {
        let mut game = Self {
            root: root.to_owned(),
            skin: Vec::new(),
            unlit: Vec::new(),
        };
        game.skin = game.read(
            "weapon/w00/005.arc",
            Some(r"weapon\w00\two005\two005"),
            arc::MATERIAL,
        )?;
        game.unlit = game.read(
            "stage/m02d/a00.arc",
            Some(r"stage\m02d\m02a00d\m02a00d"),
            arc::MATERIAL,
        )?;
        Ok(game)
    }

    /// The file of one kind in an archive: the one called `name`, or the first.
    pub fn read(&self, archive: &str, name: Option<&str>, kind: u32) -> Result<Vec<u8>> {
        let path = self.root.join(archive);
        let data =
            fs::read(&path).with_context(|| format!("the game has no {}", path.display()))?;
        arc::entries(&data)?
            .iter()
            .find(|e| e.kind == kind && name.is_none_or(|n| e.name == n))
            .with_context(|| format!("{archive} is not the game's own"))?
            .unpack()
    }

    /// One archive with several models: name, model, the meshes that glow and how their light moves.
    pub fn archive(&self, models: Vec<(String, Raw, Vec<usize>, Option<f32>)>) -> Result<Vec<u8>> {
        let mut assets = Vec::new();
        for (name, raw, glow, flow) in models {
            assets.extend(convert(&name, raw, &glow, flow, self).context(name.clone())?);
        }
        assets.sort_by_key(|a| match a.kind {
            arc::TEXTURE => 0,
            arc::MATERIAL => 1,
            _ => 2,
        });
        arc::encode(&assets)
    }
}

/// GU's hunter: logical joint, parent, GU's offset from it and where Frontier's model rests on it.
struct Joint(u8, Option<u8>, [f32; 3], [f32; 3]);
fn hunter(female: bool) -> Vec<Joint> {
    let (clavicle, shoulder) = if female { (3., 13.5) } else { (4., 14.5) };
    let mut joints = vec![
        Joint(0, None, [0., 0., 0.], [0., 0., 0.]),
        Joint(1, Some(0), [0., 0., 0.], [0., 0., 0.]),
        Joint(2, Some(1), [0., 15.4, 0.], [0., 14.4, 0.]),
        Joint(3, Some(2), [0., 22.7, -5.5], [0., 37.1, -5.5]),
        Joint(4, Some(3), [0., 12.8, 3.5], [0., 49.4, -2.]),
    ];
    for (first, s) in [(5, 1.), (9, -1.)] {
        joints.extend([
            Joint(
                first,
                Some(2),
                [s * clavicle, 19.6, -2.],
                [s * 4., 34., -2.],
            ),
            Joint(
                first + 1,
                Some(first),
                [s * shoulder, 2., 0.],
                [s * 18.5, 36., -2.],
            ),
            Joint(
                first + 2,
                Some(first + 1),
                [s * 27.5, 0., 0.],
                [s * 46., 36., -2.],
            ),
            Joint(
                first + 3,
                Some(first + 2),
                [s * 26., 0., 0.],
                [s * 72., 36., -2.],
            ),
        ]);
    }
    for (first, s) in [(14, 1.), (17, -1.)] {
        joints.extend([
            Joint(first, Some(0), [s * 10., -18.6, 0.], [s * 10., -18.6, 0.]),
            Joint(first + 1, Some(first), [0., -40., 0.], [s * 10., -58.6, 0.]),
            Joint(
                first + 2,
                Some(first + 1),
                [0., -36., 0.],
                [s * 10., -94.6, 0.],
            ),
        ]);
    }
    joints
}

const CHAIN: u32 = 0x535d969f;
/// GU's chain resource for the hanging pieces of a model.
fn chain(pieces: &[Hanging]) -> Vec<u8> {
    let mut out = b"CTC\0".to_vec();
    let mut put = |v: &[u32]| v.iter().for_each(|x| out.extend(x.to_le_bytes()));
    let f = f32::to_bits;
    put(&[
        0x16,
        0,
        1000,
        pieces.len() as u32,
        pieces.iter().map(|p| p.at.len() as u32).sum(),
        0,
        f(1. / 60.),
        f(1.),
        0,
        f(1.),
        f(1.),
        f(1.),
        0x0101_0101,
        0x101,
    ]);
    // gravity, then damping, spring and limits inside the range GU's own capes use
    for piece in pieces {
        let n = piece.at.len() as u32;
        put(&[n, 0x2304, !0, 1, 1, 0, 0, 0, 0, f(-1500.), 0, 0]);
        put(&[f(0.1), f(1.), f(0.015), f(1.), f(80.), 0, f(0.1), 0]);
    }
    let nodes = pieces
        .iter()
        .flat_map(|p| p.at.iter().enumerate().map(|n| (&p.at, n)));
    for (joint, (at, (i, p))) in (20..).zip(nodes) {
        let x = at.get(i + 1).map_or(Vec3::X, |q| (*q - *p).normalize());
        let z = if i + 1 < at.len() { Vec3::X } else { Vec3::Z };
        let y = z.cross(x);
        put(&[joint | (u32::from(i == 0) << 16), 0x0101_0001, f(5.), 0]);
        put(&[x, y, z].map(|v| [f(v.x), f(v.y), f(v.z), 0]).concat());
        put(&[f(p.x), f(p.y + 1.), f(p.z), f(1.)]);
        put(&[f([0.5, 0.4, 0.4, 0.79][i.min(3)]), f(1.), f(1.), 0]);
    }
    out
}

/// Light that moves as Frontier draws it: over `flow` frames that fill the texture's height, one below
/// another, or sliding down that share of the height when it is under 1. 30 steps make a second.
fn moving(flow: f32) -> Result<Animation> {
    let at = |v: f32| [0., v, 1., 1., 0.];
    let (interpolation, keys) = if flow < 1. {
        (Interpolation::Linear, vec![(0, at(0.)), (64, at(flow))])
    } else {
        let frames = (0..flow as u32).map(|i| (i * 4, at(i as f32 / flow)));
        (Interpolation::Step, frames.collect())
    };
    ensure!(
        flow > 0. && (flow < 1. || flow.fract() == 0. && (2. ..=64.).contains(&flow)),
        "models.json: flow is a share of the texture under 1 or a number of frames from 2 to 64"
    );
    Ok(Animation {
        name: 0,
        duration: if flow < 1. { 64 } else { flow as u32 * 4 },
        looping: true,
        auto_play: true,
        tracks: vec![Track::Uv {
            set: UvSet::First,
            interpolation,
            keys,
        }],
    })
}

fn convert(
    name: &str,
    raw: Raw,
    glow: &[usize],
    flow: Option<f32>,
    game: &Game,
) -> Result<Vec<Asset>> {
    let Raw {
        parts,
        hanging,
        hung,
        own,
        meshes,
        images,
    } = raw;
    let groups: Vec<u8> = meshes.iter().map(|m| m.group).collect();
    let mut objects = Vec::new();
    let mut rows = Vec::new();
    let mut layers = SkinLayers {
        colors: BTreeMap::new(),
        secondary_uv: BTreeMap::new(),
        sort_keys: BTreeMap::new(),
    };
    let mut blends = BTreeMap::new();
    let mut maps = mrl::SkinMaps::new(&game.skin);
    let armour = name.starts_with("armor");
    let female = name.contains(r"\f_");
    let mut joints = hunter(female);
    for piece in &hanging {
        let mut parent = piece.from;
        let start = joints.iter().find(|j| j.0 == parent);
        let mut from = Vec3::from(start.context("a piece hangs from an unknown joint")?.3);
        for &p in &piece.at {
            let id = joints.last().map_or(0, |j| j.0).max(19) + 1;
            joints.push(Joint(id, Some(parent), (p - from).into(), p.into()));
            (parent, from) = (id, p);
        }
    }
    let black = images.len(); // the texture after the model's own
    let skin = black + 1;
    for (mesh, mut m) in meshes.into_iter().enumerate() {
        if armour {
            for v in &mut m.vertices {
                v.bones = v
                    .bones
                    .map(|id| joints.iter().position(|b| b.0 == id).unwrap_or(0) as u8);
            }
        }
        let strip = m
            .indices
            .as_chunks::<3>()
            .0
            .iter()
            .flat_map(|t| [t[0], t[1], t[2], u16::MAX])
            .collect();
        let row = mesh as u32;
        if glow.contains(&mesh) {
            layers.colors.insert(mesh, vec![[255; 4]; m.vertices.len()]);
            layers.sort_keys.insert(row, 1);
            blends.insert(row, SkinBlend::AddAlpha);
            maps.unlit.insert(
                row,
                mrl::UnlitSkin {
                    uv_anim: mrl::StageUvAnim::None,
                    color: [1.; 4],
                    double_sided: true,
                    depth_bias: 0,
                },
            );
        }
        rows.push(mrl::Material {
            name: format!("fz_mat_{mesh:03}"),
            albedo: m.image.unwrap_or(skin),
            cutout: m.cutout,
        });
        objects.push(MeshGroup {
            vertices: m.vertices,
            strips: BTreeMap::from([(row, strip)]),
        });
    }
    ensure!(
        glow.iter().all(|&g| g < rows.len()),
        "models.json: glow names a mesh that is not there"
    );
    let mut assets = Vec::new();
    for (i, image) in images.iter().enumerate() {
        let data = tex::rgba8(image.width, image.height, &image.rgba)?;
        assets.push(Asset {
            name: format!("{name}_t{i}"),
            kind: arc::TEXTURE,
            data,
        });
    }
    let data = tex::rgba8(1, 1, &[0, 0, 0, 255])?;
    assets.push(Asset {
        name: format!("{name}_t{black}"),
        kind: arc::TEXTURE,
        data,
    });
    let arms = rows.iter().position(|m| m.albedo == skin);
    if arms.is_some() {
        let sex = if female { "f" } else { "m" };
        let texture = format!(r"player\mod\common\{sex}_skin_BM");
        let body = if female {
            "player/com/f/107/body.arc"
        } else {
            "player/com/m/717/body.arc"
        };
        let data = game.read(body, Some(&texture), arc::TEXTURE)?;
        assets.push(Asset {
            name: texture,
            kind: arc::TEXTURE,
            data,
        });
    }
    let paths: Vec<_> = assets.iter().map(|a| a.name.clone()).collect();
    let mut data = mrl::encode_skin_with_maps(
        &game.skin,
        &paths,
        &rows,
        black,
        &blends,
        Some(&game.unlit),
        Some(&maps),
    )?;
    for &g in glow {
        match flow {
            Some(flow) => animation::attach(&mut data, g, 0, &[moving(flow)?])?,
            None => {
                mrl::animate_opacity(&mut data, g as u32, &[(0, 0.25), (60, 0.9), (120, 0.25)])?
            }
        }
    }
    mrl::show_backfaces(&mut data)?;
    if let Some(i) = arms {
        // Row word 6, bits 21-22: 0 plain, 2 skin, 3 armour pigment.
        let at = u32::from_le_bytes(data[24..28].try_into()?) as usize + 60 * i + 26;
        data[at] = data[at] & !0x60 | 0x40;
    }
    assets.push(Asset {
        name: name.to_owned(),
        kind: arc::MATERIAL,
        data,
    });
    let (bones, ids): (Vec<_>, Vec<_>) = if armour {
        joints
            .iter()
            .map(|&Joint(id, parent, local, rest)| {
                let bone = Bone {
                    parent: parent
                        .and_then(|p| joints.iter().position(|b| b.0 == p).map(|i| i as u8)),
                    local: Mat4::from_translation(local.into()),
                    world: Mat4::from_translation(rest.into()),
                };
                (bone, id)
            })
            .unzip()
    } else if !own.is_empty() {
        own.into_iter()
            .zip(0..)
            .map(|((parent, local, world), id)| {
                (
                    Bone {
                        parent,
                        local,
                        world,
                    },
                    id,
                )
            })
            .unzip()
    } else {
        parts
            .iter()
            .map(|&(id, rest)| {
                let from = hung.filter(|h| h.0 == id).map_or(0, |h| h.1);
                let parent = parts.iter().position(|p| p.0 == from).unwrap_or(0);
                let bone = Bone {
                    parent: (id != 0).then_some(parent as u8),
                    local: Mat4::from_translation(
                        rest - if id == 0 { Vec3::ZERO } else { parts[parent].1 },
                    ),
                    world: Mat4::from_translation(rest),
                };
                (bone, id)
            })
            .unzip()
    };
    if !hanging.is_empty() {
        assets.push(Asset {
            name: name.to_owned(),
            kind: CHAIN,
            data: chain(&hanging),
        });
    }
    let names: Vec<_> = rows.into_iter().map(|m| m.name).collect();
    let mut data = encode_layered_skin(&bones, &objects, &names, &ids, &BTreeMap::new(), &layers)?;
    let at = u32::from_le_bytes(data[0x30..0x34].try_into()?) as usize;
    let count = usize::from(u16::from_le_bytes([data[8], data[9]]));
    ensure!(count == groups.len(), "unexpected number of meshes");
    for (i, group) in groups.into_iter().enumerate() {
        data[at + 48 * i + 4] = group;
    }
    assets.push(Asset {
        name: name.to_owned(),
        kind: arc::MODEL,
        data,
    });
    Ok(assets)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn each_hanging_piece_starts_a_chain_of_its_own() {
        let at = |x: f32| [0., -10., -20.].map(|y| Vec3::new(x, y, 0.)).into();
        let data = chain(&[-5., 5.].map(|x| Hanging { from: 0, at: at(x) }));
        assert_eq!(data.len(), 60 + 2 * 80 + 6 * 96);
        let first: Vec<_> = (0..6)
            .map(|i| u32::from_le_bytes(data[220 + 96 * i..][..4].try_into().unwrap()))
            .collect();
        assert_eq!(first, [0x10014, 21, 22, 0x10017, 24, 25]);
    }

    #[test]
    fn light_moves_by_frames_or_slides() {
        let keys = |flow| match moving(flow).unwrap().tracks.pop() {
            Some(Track::Uv { keys, .. }) => keys,
            _ => unreachable!(),
        };
        let frames = keys(16.);
        assert_eq!(frames.len(), 16);
        assert_eq!(frames[15], (60, [0., 15. / 16., 1., 1., 0.]));
        assert_eq!(keys(0.25)[1], (64, [0., 0.25, 1., 1., 0.]));
        assert!([0., 1., 2.5, 65.].iter().all(|&f| moving(f).is_err()));
    }
}
