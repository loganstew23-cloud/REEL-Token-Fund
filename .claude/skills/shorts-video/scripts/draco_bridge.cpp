// Minimal Blender glTF Draco encoder + decoder bridge (same C API as Blender's intern/draco), built against libdraco.
#include <draco/compression/encode.h>
#include <draco/compression/decode.h>
#include <map>
#include <vector>
#include <draco/mesh/mesh.h>
#include <cstring>
#include <memory>
#include <string>
using namespace draco;
struct Enc { Mesh mesh; uint32_t level = 7, qPos = 14, qNrm = 10, qUV = 12, qCol = 10, qGen = 12; EncoderBuffer buf; uint32_t nV = 0, nI = 0; };
static int comps(const char *t) { std::string s(t); if (s == "SCALAR") return 1; if (s == "VEC2") return 2; if (s == "VEC3") return 3; if (s == "VEC4") return 4; if (s == "MAT2") return 4; if (s == "MAT3") return 9; if (s == "MAT4") return 16; return 1; }
static DataType dtype(size_t ct) { switch (ct) { case 5120: return DT_INT8; case 5121: return DT_UINT8; case 5122: return DT_INT16; case 5123: return DT_UINT16; case 5125: return DT_UINT32; default: return DT_FLOAT32; } }
static size_t dsize(size_t ct) { switch (ct) { case 5120: case 5121: return 1; case 5122: case 5123: return 2; default: return 4; } }
struct Dec { std::unique_ptr<Mesh> mesh; std::map<uint32_t, std::vector<uint8_t>> attrs; std::vector<uint8_t> idx; };
template <typename T> static void conv(const PointAttribute *a, uint32_t n, int c, std::vector<uint8_t> &out) {
  out.resize((size_t)n * c * sizeof(T)); T *o = (T *)out.data();
  for (uint32_t i = 0; i < n; i++) a->ConvertValue<T>(a->mapped_index(PointIndex(i)), (int8_t)c, o + (size_t)i * c); }
extern "C" {
void *encoderCreate(uint32_t n) { auto e = new Enc(); e->mesh.set_num_points(n); return e; }
void encoderRelease(void *e) { delete (Enc *)e; }
void encoderSetCompressionLevel(void *e, uint32_t l) { ((Enc *)e)->level = l; }
void encoderSetQuantizationBits(void *e, uint32_t p, uint32_t n, uint32_t u, uint32_t c, uint32_t g) { auto x = (Enc *)e; x->qPos = p; x->qNrm = n; x->qUV = u; x->qCol = c; x->qGen = g; }
uint32_t encoderSetAttribute(void *e, char *name, size_t ct, char *type, void *data, bool normalized) {
  auto x = (Enc *)e; std::string nm(name); GeometryAttribute::Type at = GeometryAttribute::GENERIC;
  if (nm == "POSITION") at = GeometryAttribute::POSITION; else if (nm == "NORMAL") at = GeometryAttribute::NORMAL;
  else if (nm.rfind("TEXCOORD", 0) == 0) at = GeometryAttribute::TEX_COORD; else if (nm.rfind("COLOR", 0) == 0) at = GeometryAttribute::COLOR;
  int c = comps(type); size_t stride = c * dsize(ct); GeometryAttribute ga; ga.Init(at, nullptr, c, dtype(ct), normalized, stride, 0);
  int id = x->mesh.AddAttribute(ga, true, x->mesh.num_points()); auto *pa = x->mesh.attribute(id);
  for (uint32_t i = 0; i < x->mesh.num_points(); i++) pa->SetAttributeValue(AttributeValueIndex(i), (uint8_t *)data + i * stride);
  return pa->unique_id(); }
void encoderSetIndices(void *e, size_t ct, uint32_t count, void *data) {
  auto x = (Enc *)e; for (uint32_t f = 0; f + 2 < count; f += 3) { Mesh::Face fc; for (int k = 0; k < 3; k++) { uint32_t v = ct == 5121 ? ((uint8_t *)data)[f + k] : ct == 5123 ? ((uint16_t *)data)[f + k] : ((uint32_t *)data)[f + k]; fc[k] = PointIndex(v); } x->mesh.AddFace(fc); } }
bool encoderEncode(void *e, uint8_t preserveOrder) {
  auto x = (Enc *)e; Encoder enc; int sp = 10 - (int)x->level; if (sp < 0) sp = 0; enc.SetSpeedOptions(sp, sp);
  if (x->qPos) enc.SetAttributeQuantization(GeometryAttribute::POSITION, x->qPos); if (x->qNrm) enc.SetAttributeQuantization(GeometryAttribute::NORMAL, x->qNrm);
  if (x->qUV) enc.SetAttributeQuantization(GeometryAttribute::TEX_COORD, x->qUV); if (x->qCol) enc.SetAttributeQuantization(GeometryAttribute::COLOR, x->qCol);
  if (x->qGen) enc.SetAttributeQuantization(GeometryAttribute::GENERIC, x->qGen);
  if (preserveOrder) enc.SetEncodingMethod(MESH_SEQUENTIAL_ENCODING);
  enc.SetTrackEncodedProperties(true);
  x->buf.Clear(); if (!enc.EncodeMeshToBuffer(x->mesh, &x->buf).ok()) return false;
  x->nV = enc.num_encoded_points(); x->nI = enc.num_encoded_faces() * 3; return true; }
uint32_t encoderGetEncodedVertexCount(void *e) { return ((Enc *)e)->nV; }
uint32_t encoderGetEncodedIndexCount(void *e) { return ((Enc *)e)->nI; }
uint64_t encoderGetByteLength(void *e) { return ((Enc *)e)->buf.size(); }
void encoderCopy(void *e, void *out) { auto x = (Enc *)e; memcpy(out, x->buf.data(), x->buf.size()); }

void *decoderCreate() { return new Dec(); }
void decoderRelease(void *d) { delete (Dec *)d; }
bool decoderDecode(void *d, void *data, size_t len) {
  DecoderBuffer b; b.Init((const char *)data, len); Decoder dec; auto r = dec.DecodeMeshFromBuffer(&b); if (!r.ok()) return false; ((Dec *)d)->mesh = std::move(r).value(); return true; }
uint32_t decoderGetVertexCount(void *d) { return ((Dec *)d)->mesh->num_points(); }
uint32_t decoderGetIndexCount(void *d) { return ((Dec *)d)->mesh->num_faces() * 3; }
bool decoderAttributeIsNormalized(void *d, uint32_t id) { auto a = ((Dec *)d)->mesh->GetAttributeByUniqueId(id); return a && a->normalized(); }
bool decoderReadAttribute(void *d, uint32_t id, size_t ct, char *type) {
  auto x = (Dec *)d; auto a = x->mesh->GetAttributeByUniqueId(id); if (!a) return false; int c = comps(type); uint32_t n = x->mesh->num_points(); auto &o = x->attrs[id];
  switch (ct) { case 5120: conv<int8_t>(a, n, c, o); break; case 5121: conv<uint8_t>(a, n, c, o); break; case 5122: conv<int16_t>(a, n, c, o); break;
    case 5123: conv<uint16_t>(a, n, c, o); break; case 5125: conv<uint32_t>(a, n, c, o); break; default: conv<float>(a, n, c, o); } return true; }
size_t decoderGetAttributeByteLength(void *d, uint32_t id) { return ((Dec *)d)->attrs[id].size(); }
void decoderCopyAttribute(void *d, uint32_t id, void *out) { auto &v = ((Dec *)d)->attrs[id]; memcpy(out, v.data(), v.size()); }
bool decoderReadIndices(void *d, size_t ct) {
  auto x = (Dec *)d; uint32_t nf = x->mesh->num_faces(); size_t es = ct == 5121 ? 1 : ct == 5123 ? 2 : 4; x->idx.resize((size_t)nf * 3 * es);
  for (uint32_t f = 0; f < nf; f++) { const auto &fc = x->mesh->face(FaceIndex(f)); for (int k = 0; k < 3; k++) { uint32_t v = fc[k].value(); size_t p = (size_t)f * 3 + k;
    if (es == 1) x->idx[p] = (uint8_t)v; else if (es == 2) ((uint16_t *)x->idx.data())[p] = (uint16_t)v; else ((uint32_t *)x->idx.data())[p] = v; } } return true; }
size_t decoderGetIndicesByteLength(void *d) { return ((Dec *)d)->idx.size(); }
void decoderCopyIndices(void *d, void *out) { auto &v = ((Dec *)d)->idx; memcpy(out, v.data(), v.size()); }
}
