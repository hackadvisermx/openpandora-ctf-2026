#!/usr/bin/env python3
"""Solver for the McEliece (scrambled GRS with random columns) CTF challenge."""

import io
import os
import pickle
import random
import struct
import zlib


class _SageStubUnpickler(pickle.Unpickler):
    """Minimal unpickler to extract matrices and vectors from Sage .sobj files."""

    def find_class(self, module, name):
        if module == "_codecs" and name == "encode":
            import codecs
            return codecs.encode
        if module == "sage.rings.integer" and name == "make_integer":
            return lambda s: int(s, 32)
        return lambda *args: (f"{module}.{name}", args)


def load_sage_matrix(path: str) -> list[list[int]]:
    with open(path, "rb") as f:
        raw = zlib.decompress(f.read())
    obj = _SageStubUnpickler(io.BytesIO(raw)).load()
    space_args = obj[1][1][1][1]
    nrows, ncols = space_args[1], space_args[2]
    data_bytes = obj[1][4][2]
    vals = struct.unpack(f"<{nrows * ncols}Q", data_bytes)
    return [list(vals[i * ncols : (i + 1) * ncols]) for i in range(nrows)]


def rref_mod(mat: list[list[int]], p: int) -> tuple[list[list[int]], list[int]]:
    m = len(mat)
    n = len(mat[0]) if m else 0
    A = [row[:] for row in mat]
    pivots = []
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = -1
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv == -1:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c], p - 2, p)
        row_r = [(x * inv) % p for x in A[r]]
        A[r] = row_r
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                row_i = A[i]
                for j in range(c, n):
                    row_i[j] = (row_i[j] - f * row_r[j]) % p
        pivots.append(c)
        r += 1
    return A[:r], pivots


def nullspace_basis(mat: list[list[int]], p: int) -> list[list[int]]:
    rref, pivots = rref_mod(mat, p)
    n = len(mat[0])
    piv_set = set(pivots)
    free = [c for c in range(n) if c not in piv_set]
    basis = []
    for fc in free:
        v = [0] * n
        v[fc] = 1
        for idx, pc in enumerate(pivots):
            v[pc] = (-rref[idx][fc]) % p
        basis.append(v)
    return basis


def transpose(mat: list[list[int]]) -> list[list[int]]:
    return [[mat[i][j] for i in range(len(mat))] for j in range(len(mat[0]))]


def distinguish_grs_columns(G: list[list[int]], n_grs: int, p: int) -> list[int]:
    """Identify the GRS columns using the shortened Schur-square distinguisher."""
    k, N = len(G), len(G[0])
    rng = random.Random(42)
    grs_cols: set[int] = set()
    trial = 0
    while len(grs_cols) < n_grs:
        I = sorted(rng.sample(range(N), 125))
        I_set = set(I)
        keep = [j for j in range(N) if j not in I_set]
        G_I = [[G[i][j] for j in I] for i in range(k)]
        coeffs = nullspace_basis(transpose(G_I), p)
        G_short = []
        for c in coeffs:
            row = [0] * len(keep)
            for i, ci in enumerate(c):
                if ci:
                    gi = G[i]
                    for idx, j in enumerate(keep):
                        row[idx] = (row[idx] + ci * gi[j]) % p
            G_short.append(row)

        piv_rows: dict[int, list[int]] = {}
        L = len(keep)
        d = len(G_short)
        for a in range(d):
            ra = G_short[a]
            for b in range(a, d):
                rb = G_short[b]
                prod = [(ra[x] * rb[x]) % p for x in range(L)]
                for c, prow in piv_rows.items():
                    if prod[c]:
                        f = prod[c]
                        for x in range(c, L):
                            prod[x] = (prod[x] - f * prow[x]) % p
                first_nz = next((x for x in range(L) if prod[x]), -1)
                if first_nz != -1:
                    inv = pow(prod[first_nz], p - 2, p)
                    piv_rows[first_nz] = [(x * inv) % p for x in prod]
                if len(piv_rows) == L:
                    break
            if len(piv_rows) == L:
                break

        sq_basis = [piv_rows[c] for c in sorted(piv_rows)]
        if len(sq_basis) < L:
            dual = nullspace_basis(sq_basis, p)
            for v in dual:
                for idx, val in enumerate(v):
                    if val:
                        grs_cols.add(keep[idx])
        trial += 1
        if trial > 50:
            raise RuntimeError(f"Failed to find all {n_grs} GRS columns (got {len(grs_cols)})")

    assert len(grs_cols) == n_grs, f"Expected {n_grs}, got {len(grs_cols)}"
    return sorted(grs_cols)


def sidelnikov_shestakov(G_grs: list[list[int]], p: int) -> tuple[list[int], list[int], list[int], list[list[int]]]:
    """Recover evaluation points alpha and multipliers v for G_grs."""
    k, n = len(G_grs), len(G_grs[0])
    rref, P = rref_mod(G_grs, p)
    assert len(P) == k
    P_set = set(P)
    F = [j for j in range(n) if j not in P_set]
    A = [[rref[i][j] for j in F] for i in range(k)]

    # Fix alpha[P[0]] = 0, alpha[P[1]] = 1, alpha[F[0]] = t
    for t in range(2, p):
        alpha = [0] * n
        alpha[P[0]] = 0
        alpha[P[1]] = 1
        alpha[F[0]] = t
        ok = True

        # Recover alpha[F[m]] for m >= 1
        for m in range(1, len(F)):
            num = (A[0][0] * A[1][m]) % p
            den = (A[1][0] * A[0][m]) % p
            R_m = (num * pow(den, p - 2, p)) % p
            U_m = (R_m * t * pow(t - 1, p - 2, p)) % p
            if U_m == 1:
                ok = False
                break
            alpha[F[m]] = (U_m * pow(U_m - 1, p - 2, p)) % p
        if not ok:
            continue

        # Recover alpha[P[i]] for i >= 2
        for i in range(2, k):
            num = (A[0][0] * A[i][1]) % p
            den = (A[i][0] * A[0][1]) % p
            S_i = (num * pow(den, p - 2, p)) % p
            K_i = (S_i * alpha[F[0]] * pow(alpha[F[1]], p - 2, p)) % p
            if K_i == 1:
                ok = False
                break
            alpha[P[i]] = ((alpha[F[0]] - K_i * alpha[F[1]]) * pow(1 - K_i, p - 2, p)) % p
        if not ok:
            continue

        if len(set(alpha)) != n:
            continue

        # Recover multipliers v
        v = [0] * n
        prod_0 = 1
        for j in range(1, k):
            prod_0 = (prod_0 * (alpha[P[0]] - alpha[P[j]])) % p
        v[P[0]] = pow(prod_0, p - 2, p)

        for m in range(len(F)):
            prod_m = 1
            for j in range(1, k):
                prod_m = (prod_m * (alpha[F[m]] - alpha[P[j]])) % p
            v[F[m]] = (A[0][m] * pow(prod_m, p - 2, p)) % p

        for i in range(1, k):
            num = 1
            den = 1
            for j in range(k):
                if j != i:
                    num = (num * (alpha[F[0]] - alpha[P[j]])) % p
                    den = (den * (alpha[P[i]] - alpha[P[j]])) % p
            v[P[i]] = (v[F[0]] * pow(A[i][0], p - 2, p) * num * pow(den, p - 2, p)) % p

        # Verify against parity check matrix of GRS(alpha, v, k)
        v_dual = []
        for x in range(n):
            pr = v[x]
            for y in range(n):
                if y != x:
                    pr = (pr * (alpha[x] - alpha[y])) % p
            v_dual.append(pow(pr, p - 2, p))

        # Check first few parity-check rows and all rows
        valid = True
        for r in range(n - k):
            h_row = [(v_dual[x] * pow(alpha[x], r, p)) % p for x in range(n)]
            for g_row in G_grs:
                dot = sum(g_row[x] * h_row[x] for x in range(n)) % p
                if dot != 0:
                    valid = False
                    break
            if not valid:
                break
        if valid:
            return alpha, v, P, rref

    raise RuntimeError("Sidelnikov-Shestakov failed to find valid (alpha, v)")


def poly_divmod(num: list[int], den: list[int], p: int) -> tuple[list[int], list[int]]:
    """Polynomial division num / den over GF(p), lowest degree first."""
    num = num[:]
    while num and num[-1] == 0:
        num.pop()
    while den and den[-1] == 0:
        den.pop()
    if len(num) < len(den):
        return [], num
    inv_lead = pow(den[-1], p - 2, p)
    q = [0] * (len(num) - len(den) + 1)
    for shift in range(len(num) - len(den), -1, -1):
        coeff = (num[shift + len(den) - 1] * inv_lead) % p
        q[shift] = coeff
        if coeff:
            for j, dj in enumerate(den):
                num[shift + j] = (num[shift + j] - coeff * dj) % p
    while num and num[-1] == 0:
        num.pop()
    return q, num


def poly_eval(poly: list[int], x: int, p: int) -> int:
    acc = 0
    for c in reversed(poly):
        acc = (acc * x + c) % p
    return acc


def berlekamp_welch(y_grs: list[int], alpha: list[int], v: list[int], k: int, p: int) -> list[int]:
    """Decode y_grs using Berlekamp-Welch."""
    n = len(y_grs)
    t_max = (n - k) // 2
    z = [(y_grs[x] * pow(v[x], p - 2, p)) % p for x in range(n)]

    # Unknowns: Q[0..k+t_max-1] (length k+t_max), E[0..t_max] (length t_max+1)
    # Equation for each x: Q(alpha_x) - z_x * E(alpha_x) = 0
    q_len = k + t_max
    e_len = t_max + 1
    mat = []
    for x in range(n):
        ax = alpha[x]
        row = []
        cur = 1
        for _ in range(q_len):
            row.append(cur)
            cur = (cur * ax) % p
        cur = (-z[x]) % p
        for _ in range(e_len):
            row.append(cur)
            cur = (cur * ax) % p
        mat.append(row)

    ns = nullspace_basis(mat, p)
    assert ns, "Berlekamp-Welch nullspace is empty"
    sol = ns[0]
    Q = sol[:q_len]
    E = sol[q_len:]
    f, rem = poly_divmod(Q, E, p)
    assert not rem, f"Non-zero remainder in Berlekamp-Welch: {rem}"
    return [(v[x] * poly_eval(f, alpha[x], p)) % p for x in range(n)]


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    p, n, k, r = 521, 256, 169, 39
    G_pub = load_sage_matrix(os.path.join(base_dir, "pubkey.sobj"))
    flag_enc = load_sage_matrix(os.path.join(base_dir, "flag_enc.sobj"))

    print(f"[*] Loaded pubkey ({len(G_pub)}x{len(G_pub[0])}) and flag_enc ({len(flag_enc)}x{len(flag_enc[0])})")

    grs_cols = distinguish_grs_columns(G_pub, n, p)
    print(f"[+] Identified {len(grs_cols)} GRS columns")

    G_grs = [[G_pub[i][j] for j in grs_cols] for i in range(k)]
    alpha, v, P, _ = sidelnikov_shestakov(G_grs, p)
    print("[+] Recovered GRS evaluation points and multipliers via Sidelnikov-Shestakov")

    # Solve for plaintext message vector m from decoded GRS codeword
    G_P_T = [[G_grs[i][P[j]] for i in range(k)] for j in range(k)]
    # Precompute inverse of G_P^T by augmenting with identity
    aug = [G_P_T[j][:] + [1 if j == idx else 0 for idx in range(k)] for j in range(k)]
    rref_aug, pivs = rref_mod(aug, p)
    assert len(pivs) == k
    inv_G_P_T = [row[k:] for row in rref_aug]

    digits = []
    for row_enc in flag_enc:
        y_grs = [row_enc[j] for j in grs_cols]
        c_grs = berlekamp_welch(y_grs, alpha, v, k, p)
        err_wt = sum(1 for a, b in zip(y_grs, c_grs) if a != b)
        print(f"[+] Decoded GRS codeword (errors on GRS part: {err_wt})")

        # c_grs[P] = m * G_P  =>  m^T = (G_P^T)^{-1} * c_grs[P]^T
        c_P = [c_grs[j] for j in P]
        m = [sum(inv_G_P_T[i][j] * c_P[j] for j in range(k)) % p for i in range(k)]
        digits.extend(m)

    padding = digits[-1]
    assert all(d == padding for d in digits[-padding:]), "Invalid padding"
    msg_digits = digits[:-padding]
    msg_int = 0
    for d in reversed(msg_digits):
        msg_int = msg_int * p + d
    flag = msg_int.to_bytes((msg_int.bit_length() + 7) // 8, "big")
    print(f"[+] FLAG: {flag.decode()}")


if __name__ == "__main__":
    main()
