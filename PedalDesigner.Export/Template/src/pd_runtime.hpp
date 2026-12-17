// pd_runtime.hpp - the hand-written part of an exported Pedal Designer engine (plan/DECISIONS.md D-003 item 2).
//
// It ports, from SpiceForge at commit 73b0f3f04f512b176db4f7f6ab7d9587c00e26bd (MIT), the pieces of the compiled engine
// that are not part of the step lambda: SolveLinearStep, LinearPortReduction.Update, the step driver, LinearOversampler
// and the control layer of SchematicProcessor. Every ported routine names its C# source and lines below. The generated
// Engine.cpp supplies the circuit's data and the translated step function through EngineSpec; nothing here knows a
// particular circuit. There is no dependency on iPlug2, and no global mutable state: two engines share nothing.
//
// Build flags: -ffp-contract=off (GCC/Clang) or /fp:precise (MSVC), so the arithmetic is the C# engine's, operation by
// operation. This file is compiled with -Wall -Wextra -Werror (/W4 /WX).
#pragma once

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <limits>
#include <vector>

namespace pd {

// A double from its IEEE bit pattern: how the emitter writes subnormal constants without relying on the compiler's parsing.
inline double fromBits(std::uint64_t bits) {
  double value;
  std::memcpy(&value, &bits, sizeof value);
  return value;
}

// ---------------------------------------------------------------------------------------------------------------------
// ComputerAlgebra.LinqCompiler.StandardMath (Dependencies/LiveSPICE/ComputerAlgebra/ComputerAlgebra/LinqCompiler/
// StandardMath.cs), the double overloads, with the same definitions. Round is Math.Round: to even.
// ---------------------------------------------------------------------------------------------------------------------
namespace sm {
inline double Abs(double x) { return x < 0 ? -x : x; }
inline double Sign(double x) { return x > 0 ? 1.0 : (x < 0 ? -1.0 : 0.0); }
inline double Min(double x, double y) { return x < y ? x : y; }
inline double Max(double x, double y) { return x > y ? x : y; }
inline double Sin(double x) { return std::sin(x); }
inline double Cos(double x) { return std::cos(x); }
inline double Tan(double x) { return std::tan(x); }
inline double Sec(double x) { return 1 / std::cos(x); }
inline double Csc(double x) { return 1 / std::sin(x); }
inline double Cot(double x) { return 1 / std::tan(x); }
inline double ArcSin(double x) { return std::asin(x); }
inline double ArcCos(double x) { return std::acos(x); }
inline double ArcTan(double x) { return std::atan(x); }
inline double ArcSec(double x) { return std::acos(1 / x); }
inline double ArcCsc(double x) { return std::asin(1 / x); }
inline double ArcCot(double x) { return std::atan(1 / x); }
inline double Sinh(double x) { return std::sinh(x); }
inline double Cosh(double x) { return std::cosh(x); }
inline double Tanh(double x) { return std::tanh(x); }
inline double Sech(double x) { return 1 / std::cosh(x); }
inline double Csch(double x) { return 1 / std::sinh(x); }
inline double Coth(double x) { return 1 / std::tanh(x); }
inline double ArcSinh(double x) { return std::log(x + std::sqrt(x * x + 1)); }
inline double ArcCosh(double x) { return std::log(x + std::sqrt(x * x - 1)); }
inline double ArcTanh(double x) { return (std::log(1 + x) - std::log(1 - x)) / 2; }
inline double ArcSech(double x) { return ArcCosh(1 / x); }
inline double ArcCsch(double x) { return ArcSinh(1 / x); }
inline double ArcCoth(double x) { return ArcTanh(1 / x); }
inline double Sqrt(double x) { return std::sqrt(x); }
inline double Exp(double x) { return std::exp(x); }
inline double Ln(double x) { return std::log(x); }
inline double Log(double x, double b) { return std::log(x) / std::log(b); }
inline double Pow(double x, double y) { return std::pow(x, y); }
inline double Floor(double x) { return std::floor(x); }
inline double Ceiling(double x) { return std::ceil(x); }
inline double Round(double x) { return std::nearbyint(x); }
// Both branches are evaluated by the caller, as in C#.
inline double If(bool x, double t, double f) { return x ? t : f; }
inline double If(double x, double t, double f) { return x != 0 ? t : f; }
}  // namespace sm

// ---------------------------------------------------------------------------------------------------------------------
// Simulation.Solve (Dependencies/LiveSPICE/Circuit/Simulation/Simulation.cs 460-510): LiveSPICE's elimination, which
// CircuitInterpreter.Eliminate (CircuitInterpreter.cs 459-461) uses, in its SIMD form when the hardware has one. The SIMD
// form does the same operation on each element, so this scalar form gives the same numbers. Rows are swapped by pointer.
// ---------------------------------------------------------------------------------------------------------------------
inline void eliminate(double** ab, int rows, int columns) {
  const int limit = std::min(rows, columns);
  for (int j = 0; j < limit; ++j) {
    int pivot = j;
    double largest = std::fabs(ab[j][j]);
    for (int i = j + 1; i < rows; ++i) {
      const double candidate = std::fabs(ab[i][j]);
      if (candidate > largest) {
        pivot = i;
        largest = candidate;
      }
    }
    if (pivot != j) std::swap(ab[pivot], ab[j]);
    double* abj = ab[j];
    const double p = abj[j];
    if (p == 0) continue;
    for (int i = 0; i < rows; ++i) {
      if (i == j) continue;
      double* abi = ab[i];
      if (abi[j] == 0.0) continue;
      const double s = abi[j] / p;
      for (int ij = j + 1; ij < columns; ++ij) abi[ij] -= abj[ij] * s;
    }
    const double inverse = 1.0 / p;
    for (int ij = j + 1; ij < columns; ++ij) abj[ij] *= inverse;
  }
}

// CircuitInterpreter.SolveLinearStep (CircuitInterpreter.cs 500-531): one joint solve, or the coupled port groups in
// dependency order. It owns the groups' row storage, which the C# keeps in the `groupRows` constant of the step lambda.
class GroupSolver {
 public:
  GroupSolver() = default;
  GroupSolver(int count, const int* length, const int* const* members) { init(count, length, members); }
  GroupSolver(const GroupSolver&) = delete;
  GroupSolver& operator=(const GroupSolver&) = delete;

  void init(int count, const int* length, const int* const* members) {
    count_ = count;
    length_ = length;
    members_ = members;
    store_.assign(static_cast<std::size_t>(count), std::vector<double>());
    rows_.assign(static_cast<std::size_t>(count), std::vector<double*>());
    for (int g = 0; g < count; ++g) {
      const std::size_t size = static_cast<std::size_t>(length[g]);
      store_[static_cast<std::size_t>(g)].assign(size * (size + 1), 0.0);
      rows_[static_cast<std::size_t>(g)].resize(size);
    }
  }

  void solve(double** augmented, double* stepSolution, int k) {
    if (count_ <= 1) {
      eliminate(augmented, k, k + 1);
      for (int p = 0; p < k; ++p) stepSolution[p] = augmented[p][k];
      return;
    }
    for (int g = 0; g < count_; ++g) {
      const int size = length_[g];
      const int* group = members_[g];
      std::vector<double>& store = store_[static_cast<std::size_t>(g)];
      std::vector<double*>& rows = rows_[static_cast<std::size_t>(g)];
      for (int r = 0; r < size; ++r)
        rows[static_cast<std::size_t>(r)] = store.data() + static_cast<std::size_t>(r) * static_cast<std::size_t>(size + 1);
      for (int r = 0; r < size; ++r) {
        const double* source = augmented[group[r]];
        double* row = rows[static_cast<std::size_t>(r)];
        double rhs = source[k];
        for (int earlier = 0; earlier < g; ++earlier)
          for (int e = 0; e < length_[earlier]; ++e) {
            const int p = members_[earlier][e];
            rhs -= source[p] * stepSolution[p];
          }
        for (int c = 0; c < size; ++c) row[c] = source[group[c]];
        row[size] = rhs;
      }
      eliminate(rows.data(), size, size + 1);
      for (int r = 0; r < size; ++r) stepSolution[group[r]] = rows[static_cast<std::size_t>(r)][size];
    }
  }

  // Back to zeros, as a fresh engine has them.
  void clear() {
    for (std::vector<double>& store : store_) std::fill(store.begin(), store.end(), 0.0);
  }

 private:
  int count_ = 0;
  const int* length_ = nullptr;
  const int* const* members_ = nullptr;
  std::vector<std::vector<double>> store_;
  std::vector<std::vector<double*>> rows_;
};

// ---------------------------------------------------------------------------------------------------------------------
// The data the generated code gives the runtime.
// ---------------------------------------------------------------------------------------------------------------------

// The ten coefficient arrays the step reads live, in LinearPortReduction's tracked order.
enum Tracked { kZr = 0, kQzr, kCPr, kCzr, kGain, kSource, kTermGain, kFreeGain, kConstraintGain, kConstraintSource, kTrackedCount };

// LinearPortReduction's constructor data and learned masks (SpiceForge/LinearPortReduction.cs at 73b0f3f). Matrices are
// row-major. Counts: k ports, m terms, dz free unknowns, `unknowns`, `parameters`, `sources`; N/L split the ports and
// TN/TL the terms (kn, kl, mn, ml long).
struct ReductionSpec {
  // `parameters` is the number of step inputs the unknowns' gains are over (LinearPortReduction's "parameters"), and
  // `runtimeParameters` the number of pots and switch contacts (ParameterValues).
  int unknowns, parameters, runtimeParameters, sources, k, m, dz, kn, kl, mn, ml;
  const int* N;
  const int* L;
  const int* TN;
  const int* TL;
  const unsigned char* affected;  // unknowns
  const double* z;                // k x m
  const double* qz;               // k x dz
  const double* cp;               // dz x m
  const double* gain;             // unknowns x parameters
  const double* sourceGain;       // unknowns x sources
  const double* g;                // unknowns x m
  const double* nz;               // unknowns x dz
  const double* ch;               // dz x parameters
  const double* cs;               // dz x sources
  const double* constant;         // unknowns
  const double* cc;               // dz
  const double* portGain;         // kl x parameters
  const double* portGainSize;     // kl x parameters
  const double* portSource;       // kl x sources
  const double* portSourceSize;   // kl x sources
  const double* portConstant;     // kl
  // For each tracked array: which entries can be nonzero, which depend on the parameters, and the value of those that don't.
  const unsigned char* used[kTrackedCount];
  const unsigned char* varies[kTrackedCount];
  const double* first[kTrackedCount];
  // CircuitInterpreter.LinearJacobian: the nonlinear terms and their partial derivatives, evaluated with every symbol 0
  // except the runtime parameters.
  int symbols;                      // inputs of evaluate
  int results;                      // outputs of evaluate
  const int* parameterSymbol;       // per runtime parameter: its index in the inputs, or -1
  const double* D;                  // m x k
  void (*evaluate)(double* values, double* results);
};

// Where the reduction writes its coefficients: the generated state's arrays, which the step lambda reads.
struct ReductionLive {
  double* const* rows[kTrackedCount];  // per tracked array, row pointers
  double* constant;                    // unknowns
  double* constraintConstant;          // dz
};

// SpiceForge/LinearPortReduction.cs, Update and its helpers (Through, Fold, Keep), at 73b0f3f, with the learning branch
// removed: an engine is always frozen. Coefficients never marked stay 0, and ones that don't vary keep their first value.
class Reduction {
 public:
  Reduction() = default;
  Reduction(const Reduction&) = delete;
  Reduction& operator=(const Reduction&) = delete;

  void init(const ReductionSpec* spec, const ReductionLive* live) {
    s_ = spec;
    live_ = live;
    const std::size_t kl = static_cast<std::size_t>(spec->kl);
    work_.assign(kl * 2 * kl, 0.0);
    workRows_.resize(kl);
    m_.assign(static_cast<std::size_t>(spec->ml) * kl, 0.0);
    jl_.assign(static_cast<std::size_t>(spec->ml) * kl, 0.0);
    through_.assign(kl, 0.0);
    throughSize_.assign(kl, 0.0);
    last_.assign(static_cast<std::size_t>(spec->runtimeParameters), 0.0);
    values_.assign(static_cast<std::size_t>(spec->symbols), 0.0);
    results_.assign(static_cast<std::size_t>(spec->results), 0.0);
    // The eliminated ports' version of each column, as vectors over the eliminated ports (the C# constructor's
    // zColumns, qzColumns, gainColumns, gainSizeColumns, sourceColumns, sourceSizeColumns).
    zColumns_.assign(static_cast<std::size_t>(spec->mn) * kl, 0.0);
    for (int c = 0; c < spec->mn; ++c)
      for (int j = 0; j < spec->kl; ++j) zColumns_[idx(c, j, spec->kl)] = spec->z[idx(spec->L[j], spec->TN[c], spec->m)];
    qzColumns_.assign(static_cast<std::size_t>(spec->dz) * kl, 0.0);
    for (int f = 0; f < spec->dz; ++f)
      for (int j = 0; j < spec->kl; ++j) qzColumns_[idx(f, j, spec->kl)] = spec->qz[idx(spec->L[j], f, spec->dz)];
    gainColumns_.assign(static_cast<std::size_t>(spec->parameters) * kl, 0.0);
    gainSizeColumns_.assign(static_cast<std::size_t>(spec->parameters) * kl, 0.0);
    for (int p = 0; p < spec->parameters; ++p)
      for (int j = 0; j < spec->kl; ++j) {
        gainColumns_[idx(p, j, spec->kl)] = spec->portGain[idx(j, p, spec->parameters)];
        gainSizeColumns_[idx(p, j, spec->kl)] = spec->portGainSize[idx(j, p, spec->parameters)];
      }
    sourceColumns_.assign(static_cast<std::size_t>(spec->sources) * kl, 0.0);
    sourceSizeColumns_.assign(static_cast<std::size_t>(spec->sources) * kl, 0.0);
    for (int x = 0; x < spec->sources; ++x)
      for (int j = 0; j < spec->kl; ++j) {
        sourceColumns_[idx(x, j, spec->kl)] = spec->portSource[idx(j, x, spec->sources)];
        sourceSizeColumns_[idx(x, j, spec->kl)] = spec->portSourceSize[idx(j, x, spec->sources)];
      }
    hasLast_ = false;
  }

  // The next update recomputes the coefficients whatever the parameters are (a reset).
  void markStale() { hasLast_ = false; }

  long rejected() const { return rejected_; }

  // LinearPortReduction.Update. Returns whether the coefficients changed.
  bool update(const double* parameters) {
    const ReductionSpec& s = *s_;
    if (hasLast_ && std::equal(last_.begin(), last_.end(), parameters)) return false;
    std::copy(parameters, parameters + s.runtimeParameters, last_.begin());
    hasLast_ = true;

    // CircuitInterpreter.LinearJacobian / EvaluateNonlinear: ports at w = 0, runtime parameters at their values.
    std::fill(values_.begin(), values_.end(), 0.0);
    for (int j = 0; j < s.runtimeParameters; ++j)
      if (s.parameterSymbol[j] >= 0) values_[static_cast<std::size_t>(s.parameterSymbol[j])] = parameters[j];
    s.evaluate(values_.data(), results_.data());
    const int kl = s.kl, kn = s.kn, ml = s.ml, mn = s.mn, dz = s.dz;
    for (int t = 0; t < ml; ++t)
      for (int j = 0; j < kl; ++j) {
        const int c = s.TL[t], p = s.L[j];
        jl_[idx(t, j, kl)] = results_[static_cast<std::size_t>(s.m + c * s.k + p)] - s.D[idx(c, p, s.k)];
      }

    // A = I - Z_LL·Jl, inverted by Gauss-Jordan with partial pivoting, in a work array kl wide on each side.
    const int width = 2 * kl;
    double* a = work_.data();
    for (int i = 0; i < kl; ++i) {
      for (int j = 0; j < width; ++j) a[idx(i, j, width)] = 0;
      for (int j = 0; j < kl; ++j) {
        double value = i == j ? 1 : 0;
        for (int t = 0; t < ml; ++t) value -= s.z[idx(s.L[i], s.TL[t], s.m)] * jl_[idx(t, j, kl)];
        a[idx(i, j, width)] = value;
      }
      a[idx(i, kl + i, width)] = 1;
    }
    for (int col = 0; col < kl; ++col) {
      int pivot = col;
      for (int i = col + 1; i < kl; ++i)
        if (std::fabs(a[idx(i, col, width)]) > std::fabs(a[idx(pivot, col, width)])) pivot = i;
      if (a[idx(pivot, col, width)] == 0) return reject();
      if (pivot != col)
        for (int j = 0; j < width; ++j) std::swap(a[idx(col, j, width)], a[idx(pivot, j, width)]);
      const double inverse = 1 / a[idx(col, col, width)];
      for (int j = 0; j < width; ++j) a[idx(col, j, width)] *= inverse;
      for (int i = 0; i < kl; ++i) {
        if (i == col || a[idx(i, col, width)] == 0) continue;
        const double factor = a[idx(i, col, width)];
        for (int j = 0; j < width; ++j) a[idx(i, j, width)] -= factor * a[idx(col, j, width)];
      }
    }

    // M = Jl·A^-1.
    for (int t = 0; t < ml; ++t)
      for (int j = 0; j < kl; ++j) {
        double value = 0;
        for (int i = 0; i < kl; ++i) value += jl_[idx(t, i, kl)] * a[idx(i, kl + j, width)];
        m_[idx(t, j, kl)] = value;
      }
    // Nothing has been written to the coefficients yet, so a bad solve can still be turned away.
    for (int t = 0; t < ml; ++t)
      for (int j = 0; j < kl; ++j)
        if (!std::isfinite(m_[idx(t, j, kl)])) return reject();

    // Each row type below is its static coefficient plus (row·M)·(the eliminated ports' version of the column).
    for (int r = 0; r < kn; ++r) {
      const int port = s.N[r];
      through(s.z, s.m, port);
      for (int c = 0; c < mn; ++c)
        live_->rows[kZr][r][c] = keep(kZr, r, c, mn, s.z[idx(port, s.TN[c], s.m)], &zColumns_[idx(c, 0, kl)], nullptr);
      for (int f = 0; f < dz; ++f)
        live_->rows[kQzr][r][f] = keep(kQzr, r, f, dz, s.qz[idx(port, f, dz)], &qzColumns_[idx(f, 0, kl)], nullptr);
    }
    for (int f = 0; f < dz; ++f) {
      through(s.cp, s.m, f);
      for (int c = 0; c < mn; ++c)
        live_->rows[kCPr][f][c] = keep(kCPr, f, c, mn, s.cp[idx(f, s.TN[c], s.m)], &zColumns_[idx(c, 0, kl)], nullptr);
      for (int h = 0; h < dz; ++h)
        live_->rows[kCzr][f][h] = keep(kCzr, f, h, dz, 0, &qzColumns_[idx(h, 0, kl)], nullptr);
      live_->constraintConstant[f] = fold(s.cc[f], s.portConstant);
      for (int p = 0; p < s.parameters; ++p)
        live_->rows[kConstraintGain][f][p] = keep(kConstraintGain, f, p, s.parameters, s.ch[idx(f, p, s.parameters)],
                                                  &gainColumns_[idx(p, 0, kl)], &gainSizeColumns_[idx(p, 0, kl)]);
      for (int x = 0; x < s.sources; ++x)
        live_->rows[kConstraintSource][f][x] = keep(kConstraintSource, f, x, s.sources, s.cs[idx(f, x, s.sources)],
                                                    &sourceColumns_[idx(x, 0, kl)], &sourceSizeColumns_[idx(x, 0, kl)]);
    }
    for (int i = 0; i < s.unknowns; ++i) {
      if (!s.affected[i]) continue;
      through(s.g, s.m, i);
      live_->constant[i] = fold(s.constant[i], s.portConstant);
      for (int p = 0; p < s.parameters; ++p)
        live_->rows[kGain][i][p] = keep(kGain, i, p, s.parameters, s.gain[idx(i, p, s.parameters)],
                                        &gainColumns_[idx(p, 0, kl)], &gainSizeColumns_[idx(p, 0, kl)]);
      for (int x = 0; x < s.sources; ++x)
        live_->rows[kSource][i][x] = keep(kSource, i, x, s.sources, s.sourceGain[idx(i, x, s.sources)],
                                          &sourceColumns_[idx(x, 0, kl)], &sourceSizeColumns_[idx(x, 0, kl)]);
      for (int c = 0; c < mn; ++c)
        live_->rows[kTermGain][i][c] = keep(kTermGain, i, c, mn, s.g[idx(i, s.TN[c], s.m)], &zColumns_[idx(c, 0, kl)], nullptr);
      for (int f = 0; f < dz; ++f)
        live_->rows[kFreeGain][i][f] = keep(kFreeGain, i, f, dz, s.nz[idx(i, f, dz)], &qzColumns_[idx(f, 0, kl)], nullptr);
    }
    return true;
  }

 private:
  static std::size_t idx(int row, int column, int columns) {
    return static_cast<std::size_t>(row) * static_cast<std::size_t>(columns) + static_cast<std::size_t>(column);
  }

  // A turned-away update keeps the previous coefficients (LinearPortReduction.Reject, outside learning).
  bool reject() {
    ++rejected_;
    return false;
  }

  // Through: through = (the matrix's row at the linear terms)·M, and the sum of its terms' magnitudes.
  void through(const double* matrix, int columns, int row) {
    const ReductionSpec& s = *s_;
    for (int j = 0; j < s.kl; ++j) {
      double value = 0, size = 0;
      for (int t = 0; t < s.ml; ++t) {
        const double weight = matrix[idx(row, s.TL[t], columns)];
        if (weight != 0) {
          value += weight * m_[idx(t, j, s.kl)];
          size += std::fabs(weight * m_[idx(t, j, s.kl)]);
        }
      }
      through_[static_cast<std::size_t>(j)] = value;
      throughSize_[static_cast<std::size_t>(j)] = size;
    }
  }

  double fold(double baseValue, const double* portValues) const {
    double value = baseValue;
    for (int j = 0; j < s_->kl; ++j)
      if (through_[static_cast<std::size_t>(j)] != 0) value += through_[static_cast<std::size_t>(j)] * portValues[j];
    return value;
  }

  // Keep, frozen: an entry never marked is 0, one that doesn't depend on the parameters is its first value.
  double keep(int array, int row, int column, int columns, double baseValue, const double* portValues, const double*) const {
    const std::size_t at = idx(row, column, columns);
    if (!s_->used[array][at]) return 0;
    if (!s_->varies[array][at]) return s_->first[array][at];
    return fold(baseValue, portValues);
  }

  const ReductionSpec* s_ = nullptr;
  const ReductionLive* live_ = nullptr;
  std::vector<double> work_, m_, jl_, through_, throughSize_, last_, values_, results_;
  std::vector<double*> workRows_;
  std::vector<double> zColumns_, qzColumns_, gainColumns_, gainSizeColumns_, sourceColumns_, sourceSizeColumns_;
  bool hasLast_ = false;
  long rejected_ = 0;
};

// ---------------------------------------------------------------------------------------------------------------------
// The control layer (SchematicProcessor.cs 420-592 at 73b0f3f).
// ---------------------------------------------------------------------------------------------------------------------

// A pot or a group of ganged pots: the parameters it sets, and each one's taper (Circuit.SweepType as its integer).
struct PotSpec {
  double initial;
  int count;
  const int* index;
  const int* sweep;
};

// A switch or a group of ganged switches: its contacts' parameters, and for each its throw, its position count, and
// whether it is the contact of a single-throw (on/off) switch.
struct SwitchSpec {
  int positions;
  int initial;
  int count;
  const int* index;
  const int* contactThrow;
  const int* contactPositions;
  const unsigned char* contactSingleThrow;
};

// Circuit.VariableResistor.AdjustWipe (Dependencies/LiveSPICE/Circuit/Components/VariableResistor.cs 88-123). Only four of
// the reverse tapers reverse the wiper there, and ReverseAntiSigmoid is not one of them; that is LiveSPICE's behaviour.
inline double adjustWipe(double x, int sweep) {
  x = std::min(std::max(x, 1e-3), 1.0 - 1e-3);
  // 5 ReverseLinear, 6 ReverseSigmoid, 8 ReverseLogarithmic, 9 ReverseAntiLogarithmic
  if (sweep == 5 || sweep == 6 || sweep == 8 || sweep == 9) x = 1 - x;
  const double e = std::exp(2.0);
  const double k = 1.8;
  switch (sweep) {
    case 3:  // Logarithmic
    case 8:  // ReverseLogarithmic
      return (std::pow(e, x) - 1.0) / (e - 1.0);
    case 4:  // AntiLogarithmic
    case 9:  // ReverseAntiLogarithmic
      return 1 - (std::pow(e, 1 - x) - 1.0) / (e - 1.0);
    case 1:  // Sigmoid
    case 6:  // ReverseSigmoid
      return 1 / (1 + std::pow(x / (1 - x), -k));
    case 2:  // AntiSigmoid
    case 7:  // ReverseAntiSigmoid
      return 1 / (1 + std::pow(x / (1 - x), -1 / k));
    default:
      return x;
  }
}

inline double potValue(double wipe, int sweep) { return adjustWipe(wipe, sweep) - 0.5; }

constexpr double kSwitchNominalResistance = 10e6;
constexpr double kSwitchSweepOpen = 1e9;
constexpr double kSwitchSweepClosed = 1;

// SwitchParameter.ValueAt (DynamicSwitches.cs 58): closed (-0.5) when the position is the contact's throw, else open (0.5).
inline double switchValue(int position, int throwIndex, int positions, bool singleThrow) {
  const bool closed = (positions == 2 && singleThrow) ? position == 1 : position == throwIndex;
  return closed ? -0.5 : 0.5;
}

class PotControl {
 public:
  void init(const PotSpec* spec) {
    spec_ = spec;
    target = rampStart_ = rampTarget_ = current_ = spec->initial;
    rampLength_ = rampDone_ = 0;
  }
  double target = 0;  // the wiper position to move to, 0 to 1
  bool moving() const { return rampDone_ < rampLength_; }
  double current() const { return current_; }
  double rampTarget() const { return rampTarget_; }
  void latch(long smoothing) {
    const double wanted = target;
    if (wanted == rampTarget_) return;
    rampStart_ = current_;
    rampTarget_ = wanted;
    rampLength_ = smoothing;
    rampDone_ = 0;
    if (smoothing == 0) current_ = wanted;
  }
  void advance(int samples) {
    if (!moving()) return;
    rampDone_ = std::min(rampLength_, rampDone_ + samples);
    current_ = rampStart_ + (rampTarget_ - rampStart_) * static_cast<double>(rampDone_) / static_cast<double>(rampLength_);
  }
  void apply(double* values) const {
    for (int k = 0; k < spec_->count; ++k) values[spec_->index[k]] = potValue(current_, spec_->sweep[k]);
  }
  // At the target at once, no ramp (a reset writes the host's values this way).
  void jumpTo(double wiper) {
    target = rampStart_ = rampTarget_ = current_ = wiper;
    rampLength_ = rampDone_ = 0;
  }

 private:
  const PotSpec* spec_ = nullptr;
  double rampStart_ = 0, rampTarget_ = 0, current_ = 0;
  long rampLength_ = 0, rampDone_ = 0;
};

class SwitchControl {
 public:
  void init(const SwitchSpec* spec) {
    spec_ = spec;
    from_.assign(static_cast<std::size_t>(spec->count), 0.0);
    to_.assign(static_cast<std::size_t>(spec->count), 0.0);
    jumpTo(spec->initial);
  }
  int target = 0;  // the position to move to
  bool moving() const { return rampDone_ < rampLength_; }
  int applied() const { return applied_; }
  void latch(long smoothing) {
    const int wanted = target;
    if (wanted == applied_) return;
    // A move that interrupts another starts from wherever the contacts have got to.
    for (int k = 0; k < spec_->count; ++k) {
      const std::size_t i = static_cast<std::size_t>(k);
      from_[i] = value(k);
      to_[i] = contactValue(k, wanted);
    }
    applied_ = wanted;
    rampLength_ = smoothing;
    rampDone_ = 0;
  }
  void advance(int samples) {
    if (moving()) rampDone_ = std::min(rampLength_, rampDone_ + samples);
  }
  void apply(double* values) const {
    for (int k = 0; k < spec_->count; ++k) values[spec_->index[k]] = value(k);
  }
  void jumpTo(int position) {
    target = applied_ = position;
    for (int k = 0; k < spec_->count; ++k) {
      const std::size_t i = static_cast<std::size_t>(k);
      from_[i] = to_[i] = contactValue(k, position);
    }
    rampLength_ = rampDone_ = 0;
  }

 private:
  double contactValue(int k, int position) const {
    return switchValue(position, spec_->contactThrow[k], spec_->contactPositions[k], spec_->contactSingleThrow[k] != 0);
  }
  static double logResistance(double v) {
    const double u = v + 0.5;
    const double r = u <= 0 ? kSwitchSweepClosed : u >= 1 ? kSwitchSweepOpen : kSwitchNominalResistance * u / (1 - u);
    return std::log(std::min(std::max(r, kSwitchSweepClosed), kSwitchSweepOpen));
  }
  // Contact k's parameter value now: on the way from `from` to `to`, its resistance moved geometrically.
  double value(int k) const {
    const std::size_t i = static_cast<std::size_t>(k);
    if (!moving() || from_[i] == to_[i]) return to_[i];
    const double x = static_cast<double>(rampDone_) / static_cast<double>(rampLength_);
    const double log = (1 - x) * logResistance(from_[i]) + x * logResistance(to_[i]);
    const double r = std::exp(log);
    const double u = r / (kSwitchNominalResistance + r);
    return u - 0.5;
  }

  const SwitchSpec* spec_ = nullptr;
  int applied_ = 0;
  std::vector<double> from_, to_;
  long rampLength_ = 0, rampDone_ = 0;
};

// ---------------------------------------------------------------------------------------------------------------------
// One engine.
// ---------------------------------------------------------------------------------------------------------------------

// The translated step lambda (CompiledCircuit.StepFunction): returns the Newton iteration count, with 0x80 set if the cap
// was hit. `state` is the generated engine's per-instance arrays.
typedef int (*StepFunction)(void* state, double time, double input, double inputPrevious, double** history, double* y);

struct EngineSpec {
  int rate;
  int oversample;
  int unknowns;
  int historyDepth;
  double substep;
  int outputCount;               // two per speaker: its anode, then its cathode
  const int* outputIndex;        // each output's unknown, or -1 if it isn't one (a grounded terminal)
  int speakers;
  const double* scales;          // 1 / V0dBFS per speaker
  bool newton;
  int parameterCount;
  double* parameters;            // the generated state's ParameterValues
  const double* initial;         // the DC operating point, per unknown: every history row starts there; y starts at 0
  StepFunction step;
  void* state;
  void (*resetScratch)(void* state);
  const ReductionSpec* reduction;  // null when the circuit has no nonlinear terms
  const ReductionLive* live;
  int potCount;
  const PotSpec* pots;
  int switchCount;
  const SwitchSpec* switches;
};

class Engine {
 public:
  // The longest run of samples stepped at once; longer blocks are done in pieces, which changes no number.
  static constexpr int kChunk = 4096;
  // How many samples at a time a block is processed while a control is moving (SchematicProcessor.SmoothingStep).
  static constexpr int kSmoothingStep = 32;

  Engine() = default;
  virtual ~Engine() {}
  Engine(const Engine&) = delete;
  Engine& operator=(const Engine&) = delete;

  // Called once by the generated engine, after its state exists. Allocates everything the engine will ever need.
  void init(const EngineSpec& spec) {
    spec_ = spec;
    const std::size_t unknowns = static_cast<std::size_t>(spec.unknowns);
    y_.assign(unknowns, 0.0);
    historyStore_.assign(static_cast<std::size_t>(spec.historyDepth) * unknowns, 0.0);
    history_.resize(static_cast<std::size_t>(spec.historyDepth));
    const std::size_t steps = static_cast<std::size_t>(kChunk) * static_cast<std::size_t>(spec.oversample);
    stepIn_.assign(steps, 0.0);
    stepOut_.assign(static_cast<std::size_t>(spec.outputCount), std::vector<double>(steps, 0.0));
    buffers_.assign(static_cast<std::size_t>(spec.outputCount), std::vector<double>(static_cast<std::size_t>(kChunk), 0.0));
    inverseFactor_ = 1.0 / spec.oversample;
    if (spec.reduction != nullptr) reduction_.init(spec.reduction, spec.live);
    pots_.resize(static_cast<std::size_t>(spec.potCount));
    for (int k = 0; k < spec.potCount; ++k) pots_[static_cast<std::size_t>(k)].init(&spec.pots[k]);
    switches_.resize(static_cast<std::size_t>(spec.switchCount));
    for (int k = 0; k < spec.switchCount; ++k) switches_[static_cast<std::size_t>(k)].init(&spec.switches[k]);
    setRamps(0, 0);
    reset();
  }

  int rate() const { return spec_.rate; }
  int potCount() const { return spec_.potCount; }
  int switchCount() const { return spec_.switchCount; }
  int potCountOfIndex() const { return spec_.potCount; }

  // The ramps' lengths, in milliseconds (SchematicProcessorOptions.PotSmoothingMilliseconds and the switch one).
  void setRamps(double potMilliseconds, double switchMilliseconds) {
    potSmoothing_ = static_cast<long>(std::nearbyint(potMilliseconds / 1000 * spec_.rate));
    switchSmoothing_ = static_cast<long>(std::nearbyint(switchMilliseconds / 1000 * spec_.rate));
  }

  // Back to a fresh engine's circuit state: the DC operating point in every history row, y, the oversampler and the
  // Newton scratch cleared; the port reduction is recomputed at the next block. The controls are left as they are.
  void reset() {
    const std::size_t unknowns = static_cast<std::size_t>(spec_.unknowns);
    for (int d = 0; d < spec_.historyDepth; ++d) {
      double* row = historyStore_.data() + static_cast<std::size_t>(d) * unknowns;
      history_[static_cast<std::size_t>(d)] = row;
      for (std::size_t i = 0; i < unknowns; ++i) row[i] = spec_.initial[i];
    }
    std::fill(y_.begin(), y_.end(), 0.0);
    time_ = 0;
    input_ = 0;
    inputPrevious_ = 0;
    upInput_ = 0;
    if (spec_.resetScratch != nullptr) spec_.resetScratch(spec_.state);
#ifdef PD_TESTING
    if (spec_.newton) ++writes_.scratch;
#endif
    if (spec_.reduction != nullptr) reduction_.markStale();
  }

  // Both ramps end at once, and the circuit's parameters are written, as a reset does with the host's current values.
  void setControlsAt(const double* wipes, const int* positions) {
    for (int k = 0; k < spec_.potCount; ++k) pots_[static_cast<std::size_t>(k)].jumpTo(wipes[k]);
    for (int k = 0; k < spec_.switchCount; ++k) switches_[static_cast<std::size_t>(k)].jumpTo(positions[k]);
    for (std::size_t k = 0; k < pots_.size(); ++k) pots_[k].apply(spec_.parameters);
    for (std::size_t k = 0; k < switches_.size(); ++k) switches_[k].apply(spec_.parameters);
#ifdef PD_TESTING
    ++writes_.parameters;
#endif
  }

  // Where each control is to go; the next process call moves it there (smoothly, if ramps are set).
  void setPot(int k, double wiper) { pots_[static_cast<std::size_t>(k)].target = wiper; }
  void setSwitch(int k, int position) { switches_[static_cast<std::size_t>(k)].target = position; }

  long cappedSteps() const { return cappedSteps_; }
#ifdef PD_TESTING
  // Test hooks (plan/PLAN.md S-010 action 2a): how often each group of arrays that docs/export/ENGINE_INVENTORY.md lists
  // is written, per engine instance, and the controls' state.
  struct WriteCounters {
    long reduction = 0, parameters = 0, scratch = 0, history = 0, oversampler = 0, jacobian = 0;
  };
  const WriteCounters& writes() const { return writes_; }
  int parameterCount() const { return spec_.parameterCount; }
  double parameterValue(int i) const { return spec_.parameters[i]; }
  double potCurrent(int k) const { return pots_[static_cast<std::size_t>(k)].current(); }
  double potRampTarget(int k) const { return pots_[static_cast<std::size_t>(k)].rampTarget(); }
  int switchApplied(int k) const { return switches_[static_cast<std::size_t>(k)].applied(); }
#endif
  long rejectedSettings() const { return spec_.reduction != nullptr ? reduction_.rejected() : 0; }

  // Whether the circuit's state is all finite (a cheap check after each block).
  bool finite() const {
    for (double v : y_)
      if (!std::isfinite(v)) return false;
    for (double v : historyStore_)
      if (!std::isfinite(v)) return false;
    return true;
  }

  // SchematicProcessor.Process for one channel (SchematicProcessor.cs 305-340). `in` and `out` may be the same array.
  void process(const double* in, double* out, int count) {
    bool smoothing = false;
    for (std::size_t k = 0; k < switches_.size(); ++k) {
      switches_[k].latch(switchSmoothing_);
      smoothing |= switches_[k].moving();
    }
    for (std::size_t k = 0; k < pots_.size(); ++k) {
      pots_[k].latch(potSmoothing_);
      smoothing |= pots_[k].moving();
    }
    for (int start = 0; start < count;) {
      const int length = smoothing ? std::min(kSmoothingStep, count - start) : count - start;
      for (std::size_t k = 0; k < pots_.size(); ++k) pots_[k].advance(length);
      for (std::size_t k = 0; k < switches_.size(); ++k) switches_[k].advance(length);
      for (std::size_t k = 0; k < pots_.size(); ++k) pots_[k].apply(spec_.parameters);
      for (std::size_t k = 0; k < switches_.size(); ++k) switches_[k].apply(spec_.parameters);
#ifdef PD_TESTING
      ++writes_.parameters;
#endif
      run(in + start, length, out + start);
      start += length;
    }
  }

 private:
  // SchematicProcessor.Run: CompiledCircuit.Run, then the speakers' (anode - cathode) · (1 / V0dBFS), summed.
  void run(const double* in, int length, double* out) {
    for (int offset = 0; offset < length;) {
      const int n = std::min(kChunk, length - offset);
      runChunk(in + offset, n, out + offset);
      offset += n;
    }
  }

  void runChunk(const double* in, int count, double* out) {
    const int factor = spec_.oversample;
    const int steps = count * factor;
    // LinearOversampler.Upsample (Oversampler.cs 59-71): linear interpolation, accumulated.
    for (int n = 0, s = 0; n < count; ++n) {
      const double delta = (in[n] - upInput_) * inverseFactor_;
      for (int j = 0; j < factor; ++j, ++s) {
        upInput_ += delta;
        stepIn_[static_cast<std::size_t>(s)] = upInput_;
      }
    }
#ifdef PD_TESTING
    ++writes_.oversampler;
#endif
    runSteps(steps);
    // LinearOversampler.Downsample (Oversampler.cs 73-85), or zeros for an output that isn't an unknown.
    for (int o = 0; o < spec_.outputCount; ++o) {
      double* to = buffers_[static_cast<std::size_t>(o)].data();
      if (spec_.outputIndex[o] >= 0) {
        const double* from = stepOut_[static_cast<std::size_t>(o)].data();
        for (int n = 0, s = 0; n < count; ++n) {
          double sum = 0;
          for (int j = 0; j < factor; ++j, ++s) sum += from[s];
          to[n] = sum * inverseFactor_;
        }
      } else {
        for (int n = 0; n < count; ++n) to[n] = 0;
      }
    }
    for (int n = 0; n < count; ++n) {
      double sum = 0;
      for (int s = 0; s < spec_.speakers; ++s)
        sum += (buffers_[static_cast<std::size_t>(2 * s)][static_cast<std::size_t>(n)] -
                buffers_[static_cast<std::size_t>(2 * s + 1)][static_cast<std::size_t>(n)]) *
               spec_.scales[s];
      out[n] = sum;
    }
  }

  // CompiledCircuit.RunSteps (CompiledCircuit.cs 142-171).
  void runSteps(int count) {
    // Runtime parameters only change between calls, so the reduced coefficients only need checking here.
    if (spec_.reduction != nullptr) {
      const bool recomputed = reduction_.update(spec_.parameters);
#ifdef PD_TESTING
      if (recomputed) ++writes_.reduction, ++writes_.jacobian;
#else
      (void)recomputed;
#endif
    }
    const int depth = spec_.historyDepth;
    const std::size_t unknowns = static_cast<std::size_t>(spec_.unknowns);
    for (int n = 0; n < count; ++n) {
      time_ += spec_.substep;
      input_ = stepIn_[static_cast<std::size_t>(n)];
      const int result = spec_.step(spec_.state, time_, input_, inputPrevious_, history_.data(), y_.data());
      if (spec_.newton && (result & 0x80) != 0) ++cappedSteps_;
#ifdef PD_TESTING
      ++writes_.history;
      if (spec_.newton) ++writes_.scratch;
#endif

      double* oldest = history_[static_cast<std::size_t>(depth - 1)];
      for (int d = depth - 1; d > 0; --d) history_[static_cast<std::size_t>(d)] = history_[static_cast<std::size_t>(d - 1)];
      std::memcpy(oldest, y_.data(), unknowns * sizeof(double));
      history_[0] = oldest;

      for (int o = 0; o < spec_.outputCount; ++o)
        stepOut_[static_cast<std::size_t>(o)][static_cast<std::size_t>(n)] = spec_.outputIndex[o] >= 0 ? y_[static_cast<std::size_t>(spec_.outputIndex[o])] : 0;
      inputPrevious_ = input_;
    }
  }

  EngineSpec spec_{};
  std::vector<double> y_, historyStore_, stepIn_;
  std::vector<double*> history_;
  std::vector<std::vector<double>> stepOut_, buffers_;
  std::vector<PotControl> pots_;
  std::vector<SwitchControl> switches_;
  Reduction reduction_;
  double time_ = 0, input_ = 0, inputPrevious_ = 0, upInput_ = 0, inverseFactor_ = 1;
  long potSmoothing_ = 0, switchSmoothing_ = 0;
  long cappedSteps_ = 0;
#ifdef PD_TESTING
  WriteCounters writes_;
#endif
};

}  // namespace pd
