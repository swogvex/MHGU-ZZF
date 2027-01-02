//! Moves a Frontier model to where GU expects it: centimetres, GU's joints and GU's rest pose.
use crate::glb::{Glb, index};
use crate::gu::{Hanging, Mesh, Raw};
use anyhow::{Context, Result, ensure};
use glam::{DMat4, DQuat, DVec3, Mat4, Vec3};
use mhgu_resource::model::Vertex;
use serde_json::Value;
use std::collections::HashMap;

/// Frontier's hunter joint (its number) as GU's logical joint: both skeletons rest in the same T pose.
const JOINT: [u8; 21] = [
    0, 0, 0, 14, 15, 16, 17, 18, 19, 1, 2, 5, 6, 7, 8, 9, 10, 11, 12, 3, 4,
];
/// Where GU's joints from 5 on rest: one side, and how far the other side's number is.
const REST: [(u8, u8, [f64; 3]); 7] = [
    (5, 4, [4., 34., -2.]),
    (6, 4, [18.5, 36., -2.]),
    (7, 4, [46., 36., -2.]),
    (8, 4, [72., 36., -2.]),
    (14, 3, [10., -18.6, 0.]),
    (15, 3, [10., -58.6, 0.]),
    (16, 3, [10., -94.6, 0.]),
];
/// A cape gets GU's chain of joints 20 to 23 down its middle, from the hunter's upper body.
const CAPE: [[f32; 3]; 4] = [
    [0., 14.4, -22.],
    [0., -8., -30.],
    [0., -34., -36.],
    [0., -60., -39.],
];

/// The joints of mhgu-mods' Accel Axes: grip, lever, drum, lid, both ends of the blast and pistons.
const ACCEL_AXE: [(u8, [f32; 3]); 7] = [
    (0, [0., 0., 0.]),
    (1, [0., -14.6, 71.8]),
    (2, [0., -17., 80.]),
    (3, [0., -27., 122.]),
    (4, [0., -9., 100.]),
    (5, [0., -20., 126.]),
    (7, [0., 0., 0.]),
];

/// Frontier's own bones from `first` down, as a piece that hangs from the hunter's joint above them.
fn hanging(nodes: &Nodes, first: usize, scale: f64) -> Result<(Vec<usize>, Hanging)> {
    let mut bones = vec![first];
    while let Some(next) = nodes.nodes[bones[bones.len() - 1]]["children"].get(0) {
        bones.push(index(next)?);
    }
    let mut at: Vec<Vec3> = bones
        .iter()
        .map(|&b| (nodes.rest(b).w_axis.truncate() * scale).as_vec3())
        .collect();
    let [.., above, last] = at[..] else {
        anyhow::bail!("models.json: a hanging piece needs two bones");
    };
    at.push(last * 2. - above);
    ensure!(
        at.windows(2).all(|p| p[0].distance(p[1]) > 0.1),
        "models.json: a hanging piece with two bones in one place"
    );
    let from = nodes.hunter(*nodes.parent.get(&first).context("a loose bone")?)?;
    Ok((bones, Hanging { from, at }))
}

/// The bones under the same top bone as `bone`, in their order, and as GU's joints. mhgu-mods' Magnet Spikes and
/// Tonfas move by Frontier's own bones; a Tonfa's two hands are two trees in one file.
#[allow(clippy::type_complexity)]
fn own(
    nodes: &Nodes,
    bone: usize,
    scale: f64,
) -> Result<(Vec<usize>, Vec<(Option<u8>, Mat4, Mat4)>)> {
    // the node that holds the whole model is not a bone
    let is_bone = |&i: &usize| nodes.name(i).contains("bone");
    let top = |i| nodes.up(i).take_while(is_bone).last();
    let tree = top(bone).context("a mesh without bones")?;
    let bones: Vec<usize> = (0..nodes.nodes.len())
        .filter(|&i| top(i) == Some(tree))
        .collect();
    let sized = |mut m: DMat4| {
        m.w_axis = (m.w_axis.truncate() * scale).extend(1.);
        m.as_mat4()
    };
    let joints = bones
        .iter()
        .map(|&i| {
            let parent = nodes
                .parent
                .get(&i)
                .and_then(|p| bones.iter().position(|b| b == p));
            let world = nodes.rest(i);
            let local = parent.map_or(world, |p| nodes.rest(bones[p]).inverse() * world);
            (parent.map(|p| p as u8), sized(local), sized(world))
        })
        .collect();
    ensure!(bones.len() < 64, "too many bones");
    Ok((bones, joints))
}

/// A list of mesh numbers in models.json; `None` when it is not there.
pub fn numbers(v: &Value) -> Result<Option<Vec<usize>>> {
    v.as_array()
        .map(|a| a.iter().map(index).collect())
        .transpose()
}

struct Nodes<'a> {
    nodes: &'a [Value],
    parent: HashMap<usize, usize>,
}

impl<'a> Nodes<'a> {
    fn new(json: &'a Value) -> Result<Self> {
        let nodes = json["nodes"].as_array().context("no nodes")?;
        let mut parent = HashMap::new();
        for (i, n) in nodes.iter().enumerate() {
            for c in n["children"].as_array().into_iter().flatten() {
                let c = index(c)?;
                ensure!(
                    c < nodes.len() && parent.insert(c, i).is_none(),
                    "bad node tree"
                );
            }
        }
        let tree = Self { nodes, parent };
        for i in 0..nodes.len() {
            ensure!(
                tree.up(i).take(nodes.len() + 1).count() <= nodes.len(),
                "bad node tree"
            );
        }
        Ok(tree)
    }
    /// The node and its parents.
    fn up(&self, i: usize) -> impl Iterator<Item = usize> + '_ {
        std::iter::successors(Some(i), |i| self.parent.get(i).copied())
    }
    fn name(&self, i: usize) -> &str {
        self.nodes
            .get(i)
            .and_then(|n| n["name"].as_str())
            .unwrap_or("")
    }
    fn numbers<const N: usize>(&self, i: usize, key: &str) -> Option<[f64; N]> {
        let list = self.nodes[i][key].as_array()?;
        Some(std::array::from_fn(|k| {
            list.get(k).and_then(Value::as_f64).unwrap_or(0.)
        }))
    }
    fn offset(&self, i: usize) -> DVec3 {
        DVec3::from(self.numbers(i, "translation").unwrap_or_default()) * 100.
    }
    /// Rest matrix in centimetres.
    fn rest(&self, i: usize) -> DMat4 {
        self.up(i).fold(DMat4::IDENTITY, |m, i| {
            let turn = self
                .numbers(i, "rotation")
                .map_or(DQuat::IDENTITY, DQuat::from_array);
            DMat4::from_rotation_translation(turn, self.offset(i)) * m
        })
    }
    /// GU's joint for a bone. A piece's own bone is the hunter joint it rests on, or else moves with its parent.
    fn hunter(&self, i: usize) -> Result<u8> {
        for i in self.up(i) {
            if let Some(n) = self.name(i).strip_prefix("hunter") {
                return JOINT
                    .get(n.parse::<usize>()?)
                    .copied()
                    .context("unknown hunter joint");
            }
            if !self.parent.contains_key(&i) {
                break;
            }
            let at: DVec3 = self.up(i).map(|i| self.offset(i)).sum();
            let near = REST.iter().flat_map(|&(j, other, [x, y, z])| {
                [(j, DVec3::new(x, y, z)), (j + other, DVec3::new(-x, y, z))]
            });
            if let Some((j, _)) = near.into_iter().find(|(_, p)| p.distance(at) < 3.5) {
                return Ok(j);
            }
        }
        Ok(0)
    }
}

/// A moving part: Frontier's bone, GU's joint (its place in the list), where GU rests it (`None`: where Frontier does) and its turn.
type Moving = (&'static str, u8, Option<[f64; 3]>, f64);
fn moving(kind: &str) -> Result<&'static [Moving]> {
    Ok(match kind {
        "weapon" | "armour" | "magnet-spike" | "tonfa" => &[],
        "switch-axe" => &[
            ("03", 2, Some([0., 0., 133.]), 1.),
            ("04", 3, Some([0., 0., 133.]), 1.),
        ],
        // GU's barrel rests open and Frontier's folded: half a turn round x
        "heavy-bowgun" => &[("02", 1, Some([0., -40., 12.]), -1.)],
        "hunting-horn" | "lance" => &[("02", 1, None, 1.)],
        "gunlance" | "light-bowgun" | "bow" => &[("02", 1, None, 1.), ("03", 2, None, 1.)],
        "accel-axe" => &[
            ("lever", 1, None, 1.),
            ("drum", 2, None, 1.),
            ("lid", 3, None, 1.),
            ("pistons", 6, None, 1.),
        ],
        _ => anyhow::bail!("models.json: unknown kind {kind:?}"),
    })
}

/// Straight lines between the points of a curve, flat past its ends.
fn curve(points: &[(f64, f64)], x: f64) -> f64 {
    let after = points.iter().position(|p| p.0 > x);
    match after {
        Some(0) => points[0].1,
        None => points[points.len() - 1].1,
        Some(i) => {
            let ((x0, y0), (x1, y1)) = (points[i - 1], points[i]);
            y0 + (y1 - y0) / (x1 - x0) * (x - x0)
        }
    }
}

/// Lifts the back edge of a sheath over its blade: curves along the blade, in centimetres.
struct Raise([Vec<(f64, f64)>; 4]);
impl Raise {
    fn read(v: &Value) -> Result<Option<Self>> {
        if v.is_null() {
            return Ok(None);
        }
        let mut curves = [const { Vec::new() }; 4];
        for (curve, key) in curves
            .iter_mut()
            .zip(["top", "bottom", "lift", "bottom_lift"])
        {
            for p in v[key]
                .as_array()
                .with_context(|| format!("models.json: raise.{key} is missing"))?
            {
                curve.push((
                    p[0].as_f64().context("bad curve")?,
                    p[1].as_f64().context("bad curve")?,
                ));
            }
            ensure!(
                !curve.is_empty() && curve.is_sorted_by(|a, b| a.0 < b.0),
                "bad curve"
            );
        }
        Ok(Some(Self(curves)))
    }
    fn apply(&self, p: &mut Vec3) {
        let [top, low, up, floor] = self.0.each_ref().map(|c| curve(c, f64::from(p.z)));
        let along = ((f64::from(p.x) - low) / (top - low)).clamp(0., 1.);
        p.x += (up * (floor + (1. - floor) * along)) as f32;
    }
}

/// For each vertex, the lowest vertex it is joined to by triangles or by standing on the same spot.
fn pieces(vertices: &[Vertex], indices: &[u16]) -> Vec<usize> {
    fn root(up: &mut [usize], mut i: usize) -> usize {
        while up[i] != i {
            up[i] = up[up[i]];
            i = up[i];
        }
        i
    }
    let mut up: Vec<usize> = (0..vertices.len()).collect();
    let mut join = |a: usize, b: usize| {
        let (a, b) = (root(&mut up, a), root(&mut up, b));
        up[a.max(b)] = a.min(b);
    };
    let mut spots = HashMap::new();
    for (i, v) in vertices.iter().enumerate() {
        let spot = (v.position * 100.)
            .to_array()
            .map(|x| x.round_ties_even() as i32);
        join(i, *spots.entry(spot).or_insert(i));
    }
    for t in indices.as_chunks::<3>().0 {
        join(t[0].into(), t[1].into());
        join(t[0].into(), t[2].into());
    }
    (0..vertices.len()).map(|i| root(&mut up, i)).collect()
}

/// A colour with its light tones lowered: white loses `amount` of itself, black nothing.
fn dim(c: u8, amount: f64) -> u8 {
    let c = f64::from(c);
    (c * (1. - amount * c / 255.)).round() as u8
}

/// Hangs the loose piece that Frontier ties to `bone` from GU's chain: rigid above it, then two joints a height.
fn cape(vertices: &mut [Vertex], indices: &[u16], own: &[bool]) -> bool {
    let piece = pieces(vertices, indices);
    let mut hangs = vec![false; vertices.len()];
    for (i, &tied) in own.iter().enumerate() {
        hangs[piece[i]] |= tied;
    }
    let height = |i: usize| -f64::from(CAPE[i][1]);
    let middle: Vec<(f64, f64)> = (0..4)
        .map(|i| {
            (
                if i == 0 {
                    -23.
                } else {
                    (height(i - 1) + height(i)) / 2.
                },
                i as f64,
            )
        })
        .collect();
    for (v, piece) in vertices.iter_mut().zip(&piece) {
        if hangs[*piece] {
            let at = curve(&middle, -f64::from(v.position.y));
            let k = at.min(2.) as usize;
            let low = (at - k as f64) as f32;
            v.bones = [[2, 20, 21, 22][k], 20 + k as u8, 0, 0];
            v.weights = [1. - low, low, 0., 0.];
        }
    }
    hangs.contains(&true)
}

pub fn build(glb: &Glb, part: &Value) -> Result<Raw> {
    let json = &glb.json;
    let kind = part["kind"]
        .as_str()
        .context("models.json: \"kind\" is missing")?;
    let (armour, moving) = (kind == "armour", moving(kind)?);
    let scale = part["scale"].as_f64().unwrap_or(1.);
    ensure!(scale > 0., "models.json: bad scale");
    let raise = Raise::read(&part["raise"])?;
    let pick = numbers(&part["meshes"])?;
    let groups = numbers(&part["groups"])?.unwrap_or_default();
    let nodes = Nodes::new(json)?;
    let mut parts: Vec<_> = if kind == "accel-axe" {
        ACCEL_AXE.map(|(id, at)| (id, at.into())).into()
    } else {
        (0..4).map(|id| (id, Vec3::ZERO)).collect()
    };
    let (mut hanging_bones, mut hanging_pieces) = (Vec::new(), Vec::new());
    ensure!(
        part["hang"].is_null() || part["hang"].is_array(),
        "models.json: \"hang\" is a list of bones"
    );
    for name in part["hang"].as_array().into_iter().flatten() {
        let name = name.as_str().context("models.json: bad hang")?;
        let first = (0..nodes.nodes.len())
            .find(|&i| nodes.name(i).ends_with(name))
            .with_context(|| format!("models.json: no bone {name}"))?;
        let (bones, piece) = hanging(&nodes, first, scale)?;
        // the tip has a joint too, but no vertices
        hanging_bones.extend(bones.into_iter().map(Some).chain([None]));
        hanging_pieces.push(piece);
    }
    ensure!(
        hanging_bones.is_empty() || armour && part["cape"].is_null() && hanging_bones.len() < 64,
        "models.json: \"hang\" is for armour, without \"cape\" and with less than 64 joints"
    );
    let keeps = matches!(kind, "magnet-spike" | "tonfa");
    let (mut own_bones, mut own_joints) = (Vec::new(), Vec::new());
    let mut meshes = Vec::new();
    let mut images = glb.images()?;
    if !part["dim"].is_null() {
        let amount = part["dim"]
            .as_f64()
            .filter(|d| (0. ..=0.5).contains(d))
            .context("models.json: \"dim\" goes from 0 to 0.5")?;
        for pixel in images
            .iter_mut()
            .flat_map(|i| i.rgba.as_chunks_mut::<4>().0)
        {
            for c in &mut pixel[..3] {
                *c = dim(*c, amount);
            }
        }
    }
    for (k, m) in json["meshes"]
        .as_array()
        .context("no meshes")?
        .iter()
        .enumerate()
    {
        if pick.as_ref().is_some_and(|p| !p.contains(&k)) {
            continue;
        }
        let p = &m["primitives"][0];
        ensure!(
            m["primitives"][1].is_null(),
            "mesh {k} has more than one part"
        );
        let a = &p["attributes"];
        let (mut pos, mut nor) = (glb.rows::<3>(&a["POSITION"])?, glb.rows::<3>(&a["NORMAL"])?);
        let (uv, tied, weight) = (
            glb.rows::<2>(&a["TEXCOORD_0"])?,
            glb.rows::<4>(&a["JOINTS_0"])?,
            glb.rows::<4>(&a["WEIGHTS_0"])?,
        );
        let n = pos.len();
        ensure!(
            [nor.len(), uv.len(), tied.len(), weight.len()] == [n; 4],
            "mesh {k}: uneven vertices"
        );
        ensure!(n > 0, "mesh {k}: no vertices");
        let rows = glb.rows::<1>(&p["indices"])?;
        ensure!(
            rows.len() % 3 == 0 && rows.iter().all(|i| (i[0] as usize) < n.min(0xffff)),
            "mesh {k}: bad triangles"
        );
        let indices: Vec<u16> = rows.iter().map(|i| i[0] as u16).collect();
        let holder = nodes
            .nodes
            .iter()
            .find(|x| x["mesh"] == k)
            .context("mesh without a node")?;
        let skin = json["skins"][index(&holder["skin"])?]["joints"]
            .as_array()
            .context("mesh without a skeleton")?;
        let bones = skin.iter().map(index).collect::<Result<Vec<_>>>()?;
        ensure!(bones.iter().all(|&b| b < nodes.nodes.len()), "bad skeleton");
        ensure!(
            tied.iter().flatten().all(|&b| (b as usize) < bones.len()),
            "mesh {k}: bad joints"
        );
        pos.iter_mut().flatten().for_each(|x| *x *= 100.);
        if keeps && own_bones.is_empty() {
            (own_bones, own_joints) = own(&nodes, bones[tied[0][0] as usize], scale)?;
        }
        let mut joint = vec![0; n];
        for (c, &bone) in bones.iter().enumerate() {
            let Some(&(_, to, rest, turn)) =
                moving.iter().find(|x| nodes.name(bone).ends_with(x.0))
            else {
                continue;
            };
            let from = nodes.rest(bone);
            let rest = rest.map_or(from.w_axis.truncate() * scale, DVec3::from);
            let back = from.inverse();
            let flip = DVec3::new(1., turn, turn);
            for i in (0..n).filter(|&i| tied[i][0] as usize == c) {
                let p = back.transform_point3(Vec3::from(pos[i]).as_dvec3()) * flip + rest / scale;
                pos[i] = p.as_vec3().into();
                nor[i] = (back.transform_vector3(Vec3::from(nor[i]).as_dvec3()) * flip)
                    .as_vec3()
                    .into();
                joint[i] = to;
            }
            parts[usize::from(to)].1 = rest.as_vec3();
        }
        let blended = if keeps {
            let at = |b| own_bones.iter().position(|o| o == b);
            let used = tied.iter().zip(&weight);
            ensure!(
                used.flat_map(|(t, w)| t.iter().zip(w))
                    .all(|(&t, &w)| w <= 0. || at(&bones[t as usize]).is_some()),
                "mesh {k}: a mesh of the other hand"
            );
            bones.iter().map(|b| at(b).unwrap_or(0) as u8).collect()
        } else if armour {
            bones
                .iter()
                .map(
                    |&b| match hanging_bones.iter().position(|&h| h == Some(b)) {
                        Some(i) => Ok(20 + i as u8),
                        None => nodes.hunter(b),
                    },
                )
                .collect::<Result<Vec<_>>>()?
        } else {
            Vec::new()
        };
        let mut vertices: Vec<Vertex> = (0..n)
            .map(|i| {
                let mut position = Vec3::from(pos[i]) * scale as f32;
                if let Some(raise) = &raise {
                    raise.apply(&mut position);
                }
                let (mut ids, mut weights) = ([joint[i], 0, 0, 0], [1., 0., 0., 0.]);
                if armour || keeps {
                    let total: f32 = weight[i].iter().sum();
                    weights = weight[i].map(|w| if total > 0. { w / total } else { 0. });
                    ids = std::array::from_fn(|k| {
                        if weights[k] > 0. {
                            blended[tied[i][k] as usize]
                        } else {
                            0
                        }
                    });
                }
                crate::gu::vertex(position, nor[i].into(), uv[i].into(), ids, weights)
            })
            .collect();
        if let Some(bone) = part["cape"].as_str() {
            let own: Vec<bool> = (0..n)
                .map(|i| {
                    (0..4).any(|k| {
                        weight[i][k] > 0. && nodes.name(bones[tied[i][k] as usize]).ends_with(bone)
                    })
                })
                .collect();
            if cape(&mut vertices, &indices, &own) {
                let at = CAPE.map(Vec3::from).into();
                hanging_pieces = vec![Hanging { from: 2, at }];
            }
        }
        let material = &json["materials"][index(&p["material"])?];
        let texture = index(&material["pbrMetallicRoughness"]["baseColorTexture"]["index"])?;
        let image = index(&json["textures"][texture]["source"])?;
        ensure!(image < images.len(), "mesh {k}: missing texture");
        let cutout = material["alphaMode"].as_str().unwrap_or("OPAQUE") != "OPAQUE";
        let group = groups.get(meshes.len()).copied().unwrap_or(0);
        ensure!(group <= 2, "models.json: a group is 0, 1 or 2");
        meshes.push(Mesh {
            group: group as u8,
            vertices,
            indices,
            image: Some(image),
            cutout,
        });
    }
    ensure!(!meshes.is_empty(), "no mesh was picked");
    ensure!(
        groups.is_empty() || groups.len() == meshes.len(),
        "models.json: groups needs one number for each mesh used"
    );
    Ok(Raw {
        parts,
        hanging: hanging_pieces,
        // GU hangs a gunlance's bolt from its barrel
        hung: (kind == "gunlance").then_some((2, 1)),
        own: own_joints,
        meshes,
        images,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn dim_lowers_only_the_light_tones() {
        assert_eq!([0, 40, 255].map(|c| dim(c, 0.3)), [0, 38, 179]);
        assert!((0..255).all(|c| dim(c, 0.5) <= dim(c + 1, 0.5)));
    }

    #[test]
    fn each_hand_of_a_tonfa_keeps_its_own_turned_bones() {
        let json = serde_json::json!({"nodes": [
            {"name": "w1bone00", "children": [1]},
            {"name": "w1bone01", "translation": [0, 0.1, 0], "rotation": [0, 0, 1, 0]},
            {"name": "w1bone02", "children": [3]},
            {"name": "w1bone03", "translation": [0.2, 0, 0]},
            {"name": "w1", "children": [0, 2]},
        ]});
        let nodes = Nodes::new(&json).unwrap();
        let (bones, joints) = own(&nodes, 3, 0.5).unwrap();
        assert_eq!(bones, [2, 3]);
        assert_eq!((joints[0].0, joints[1].0), (None, Some(0)));
        assert_eq!(joints[1].2.w_axis.truncate(), Vec3::new(10., 0., 0.));
        let (bones, joints) = own(&nodes, 1, 1.).unwrap();
        assert_eq!(bones, [0, 1]);
        assert_eq!(joints[1].1.w_axis.truncate(), Vec3::new(0., 10., 0.));
        assert_eq!(joints[1].1.x_axis.x, -1.);
    }

    #[test]
    fn curve_is_flat_past_its_ends() {
        let c = [(0., 1.), (10., 3.)];
        assert_eq!(
            [-5., 0., 5., 10., 99.].map(|x| curve(&c, x)),
            [1., 1., 2., 3., 3.]
        );
    }

    #[test]
    fn zzf_own_axes_have_every_moving_part() {
        for file in [
            "volja_kaldera",
            "zinogre_accel",
            "dora_accel",
            "varu_accel",
            "ina_accel",
            "hyu_accel",
            "toa_accel",
            "keo_accel",
            "esp_accel",
            "ora_accel",
            "wei_accel",
            "disu_accel",
            "elz_accel",
            "gao_accel",
            "yam_accel",
            "zer_accel",
        ] {
            let data =
                std::fs::read(format!("{}/axes/{file}.glb", env!("CARGO_MANIFEST_DIR"))).unwrap();
            let part = serde_json::json!({ "kind": "accel-axe" });
            let raw = build(&Glb::parse(&data).unwrap(), &part).unwrap();
            assert!(
                raw.parts
                    .iter()
                    .zip(ACCEL_AXE)
                    .all(|(a, b)| { a.0 == b.0 && a.1.distance(b.1.into()) < 0.001 })
            );
            assert_eq!(raw.meshes.len(), 2);
            for bone in [0, 1, 2, 3, 6] {
                assert!(raw.meshes[0].vertices.iter().any(|v| v.bones[0] == bone));
            }
        }
    }

    #[test]
    fn groups_name_every_mesh() {
        let file = concat!(env!("CARGO_MANIFEST_DIR"), "/axes/volja_kaldera.glb");
        let data = std::fs::read(file).unwrap();
        let glb = Glb::parse(&data).unwrap();
        let read = |groups: &[u8]| {
            let part = serde_json::json!({ "kind": "accel-axe", "groups": groups });
            build(&glb, &part).map(|raw| raw.meshes.iter().map(|m| m.group).collect::<Vec<_>>())
        };
        assert_eq!(read(&[0, 2]).unwrap(), [0, 2]);
        assert!(read(&[1]).is_err() && read(&[0, 3]).is_err() && read(&[0, 1, 2]).is_err());
    }

    #[test]
    fn pieces_join_by_triangle_and_by_spot() {
        let at = |x: f32| {
            crate::gu::vertex(
                Vec3::new(x, 0., 0.),
                Vec3::Y,
                glam::Vec2::ZERO,
                [0; 4],
                [1., 0., 0., 0.],
            )
        };
        let v = [at(0.), at(1.), at(2.), at(2.), at(3.), at(4.), at(9.)];
        assert_eq!(pieces(&v, &[0, 1, 2, 3, 4, 5]), [0, 0, 0, 0, 0, 0, 6]);
    }
}
