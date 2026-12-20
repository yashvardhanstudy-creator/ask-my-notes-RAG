# Elliptic Curve Cryptography (ECC)

## Motivation for Elliptic Curve Cryptography

Public-key (asymmetric) cryptographic algorithms play an important role in providing security services:

* Key management
* Confidentiality
* User authentication
* Digital signatures

Public-key cryptography systems rely on the computational hardness of mathematical problems:

* **RSA:** based on the integer factorization problem.
* **Diffie-Hellman (DH):** based on the discrete logarithm problem.

**Main problem with conventional public-key systems:**

* Key sizes must be very large to meet high security requirements.
* Larger keys result in lower speed and higher bandwidth consumption.

**Solution:** Elliptic Curve Cryptography (ECC), which provides equivalent security with much smaller key sizes.

## Introduction to Elliptic Curves: The Square Pyramid Puzzle

**Puzzle:** What is the number of balls that can be piled as a square pyramid and also rearranged into a square array?

Let $x$ be the height of the pyramid. The number of balls in the pyramid is:

$$
1^2 + 2^2 + 3^2 + \dots + x^2 = \frac{x(x+1)(2x+1)}{6}
$$

We also want this total to be a perfect square $y^2$, giving the curve:

$$
y^2 = \frac{x(x+1)(2x+1)}{6}
$$

Curves of this nature are called **elliptic curves**.

## Method of Diophantus

The Method of Diophantus uses a set of known points on a curve to produce new points.

### Example 1: Line through $(0, 0)$ and $(1, 1)$

Two trivial solutions to $y^2 = \frac{x(x+1)(2x+1)}{6}$ are $(0, 0)$ and $(1, 1)$. The equation of the line through these points is:

$$
y = x
$$

Substituting $y = x$ into the curve and rearranging terms gives:

$$
x^3 - \frac{3}{2}x^2 + \frac{1}{2}x = 0
$$

We know that for any roots $a, b, c$:

$$
(x-a)(x-b)(x-c) = x^3 - (a+b+c)x^2 + (ab+bc+ac)x - abc
$$

Comparing the $x^2$ coefficients with the two known roots $a = 0$ and $b = 1$:

$$
0 + 1 + x = \frac{3}{2} \implies x = \frac{1}{2}
$$

This yields the new point $\left(\frac{1}{2}, \frac{1}{2}\right)$ and, by symmetry across the $x$-axis, another point $\left(\frac{1}{2}, -\frac{1}{2}\right)$.

### Exercise: Line through $\left(\frac{1}{2}, -\frac{1}{2}\right)$ and $(1, 1)$

**Problem:** Find another point on the curve using Diophantus's method with $\left(\frac{1}{2}, -\frac{1}{2}\right)$ and $(1, 1)$.

**Solution:** The line through $\left(\frac{1}{2}, -\frac{1}{2}\right)$ and $(1, 1)$ is:

$$
y = 3x - 2
$$

Intersecting with the curve gives a cubic whose $x^2$ coefficient sums to $\frac{51}{2}$:

$$
\frac{1}{2} + 1 + x = \frac{51}{2} \implies x = 24, \quad y = 70
$$

Thus, with $y^2 = 70^2 = 4900$ balls, they can be arranged either as a square pyramid of height $24$ or as a $70 \times 70$ square array.

## Weierstrass Equation

In most situations, an elliptic curve $E$ is the graph of an equation of the form:

$$
y^2 = x^3 + Ax + B
$$

where $A$ and $B$ are constants. This is the **Weierstrass equation** of an elliptic curve.

Here, $A, B, x,$ and $y$ belong to a field such as the rational numbers ($\mathbb{Q}$), real numbers ($\mathbb{R}$), complex numbers ($\mathbb{C}$), prime finite fields ($\mathbb{F}_p$), or binary Galois fields ($GF(2^m)$). If $K$ is the field where $A, B \in K$, we say $E$ is defined over $K$.

### Points on an Elliptic Curve

For points with coordinates in a field $L$, we write $E(L)$. By definition, this set always includes the **point at infinity** $\mathcal{O}$:

$$
E(L) = \{\mathcal{O}\} \cup \{(x, y) \in L \times L \mid y^2 = x^3 + Ax + B\}
$$

For an elliptic curve to be non-singular (no cusps or self-intersections) and form a group, it must satisfy:

$$
4A^3 + 27B^2 \neq 0
$$

## Adding Points on an Elliptic Curve

Given an elliptic curve $E: y^2 = x^3 + Ax + B$ and two points $P_1(x_1, y_1)$ and $P_2(x_2, y_2)$ on $E$, we define point addition $P_1 + P_2 = P_3$ geometrically:

1. Draw a line $L$ through $P_1$ and $P_2$.
2. Find the third intersection point $P_3'$ with the curve.
3. Reflect $P_3'$ across the $x$-axis to obtain $P_3$.

### Case I: $P_1 \neq P_2$ and neither point is $\mathcal{O}$

* If $x_1 = x_2$ (vertical line, i.e., $P_2 = -P_1$), then $P_1 + P_2 = \mathcal{O}$.
* If $x_1 \neq x_2$, the slope of the line $L$ passing through $P_1$ and $P_2$ is:

$$
m = \frac{y_2 - y_1}{x_2 - x_1}
$$

The line equation is $y = m(x - x_1) + y_1$. Substituting into $E$ gives:

$$
(m(x - x_1) + y_1)^2 = x^3 + Ax + B \implies 0 = x^3 - m^2x^2 + \dots
$$

Using Vieta's formula for the sum of the three roots ($x_1 + x_2 + x_3 = m^2$) and reflecting across the $x$-axis yields $P_3 = (x_3, y_3)$:

$$
x_3 = m^2 - x_1 - x_2, \qquad y_3 = m(x_1 - x_3) - y_1
$$

### Case II: Point Doubling ($P_1 = P_2 = (x_1, y_1)$)

When the two points coincide, $L$ is the **tangent line** to the curve at $P_1$.

* If $y_1 = 0$ (vertical tangent), then $P_1 + P_1 = 2P_1 = \mathcal{O}$.
* If $y_1 \neq 0$, implicit differentiation gives $2y \frac{dy}{dx} = 3x^2 + A$, so the slope is:

$$
m = \frac{3x_1^2 + A}{2y_1}
$$

Substituting the tangent line $y = m(x - x_1) + y_1$ into $E$ and reflecting across the $x$-axis gives:

$$
x_3 = m^2 - 2x_1, \qquad y_3 = m(x_1 - x_3) - y_1
$$

### Case III: Identity Element ($P_2 = \mathcal{O}$)

$$
P_1 + \mathcal{O} = P_1
$$

## Group Law

Point addition on an elliptic curve $E$ satisfies:

* **Commutativity:** $P_1 + P_2 = P_2 + P_1$ for all $P_1, P_2 \in E$.
* **Identity:** $P + \mathcal{O} = P$ for all $P \in E$.
* **Inverses:** For every $P \in E$, there exists $P' = -P \in E$ such that $P + (-P) = \mathcal{O}$.
* **Associativity:** $(P_1 + P_2) + P_3 = P_1 + (P_2 + P_3)$ for all $P_1, P_2, P_3 \in E$.

Thus, the points on $E$ form an **additive abelian group** with $\mathcal{O}$ as the identity element.

## Scalar Multiplication (Integer Times a Point)

Let $k$ be a positive integer and $P \in E$. Then:

$$
kP = \underbrace{P + P + \dots + P}_{k \text{ times}}
$$

**Efficient computation (double-and-add / successive doubling):**

For example, to compute $19P$:

* Compute $2P$, $4P = 2P + 2P$, $8P = 4P + 4P$, $16P = 8P + 8P$.
* Combine: $19P = 16P + 2P + P$.

Over the rational numbers, coordinate sizes grow very rapidly. Cryptography solves this by working over **finite fields**.

## Elliptic Curves in Cryptography

Elliptic curve systems were first proposed for cryptography independently in 1985 by **Neal Koblitz** and **Victor Miller**.

### Why Finite Fields?

Elliptic curves over the real numbers are slow, infinite, and suffer from rounding errors. Cryptographic schemes require fast and exact arithmetic, so they primarily use two types of finite fields:

* **Prime fields** $\mathbb{F}_p$, where $p$ is a prime number.
* **Binary fields** $\mathbb{F}_{2^m}$ (i.e., $GF(2^m)$), where $m$ is a positive integer.

### Example 1: Elliptic Curve over $\mathbb{F}_{23}$

Consider $E: y^2 = x^3 + x$ over $\mathbb{F}_{23}$ ($A = 1, B = 0$).

Check whether $(9, 5)$ lies on the curve:

$$
y^2 \bmod 23 = 25 \bmod 23 = 2
$$

$$
(x^3 + x) \bmod 23 = (729 + 9) \bmod 23 = 738 \bmod 23 = 2
$$

Since $2 = 2$, $(9, 5)$ is on the curve.

The 23 finite points satisfying $y^2 \equiv x^3 + x \pmod{23}$ (excluding $\mathcal{O}$) are:

$$(0,0), (1,5), (1,18), (9,5), (9,18), (11,10), (11,13), (13,5), (13,18), (15,3), (15,20), (16,8), (16,15), (17,10), (17,13), (18,10), (18,13), (19,1), (19,22), (20,4), (20,19), (21,6), (21,17)$$

### Example 2: Elliptic Curve over $\mathbb{F}_5$

**Exercise:** Let $E$ be the curve $y^2 = x^3 + x + 1$ over $\mathbb{F}_5$. Find all points on $E(\mathbb{F}_5)$.

| $x$ | $x^3 + x + 1 \pmod{5}$ | $y \pmod{5}$ | Points on $E(\mathbb{F}_5)$ |
| --- | --- | --- | --- |
| 0 | 1 | $\pm 1 \equiv 1, 4$ | $(0, 1), (0, 4)$ |
| 1 | 3 | none (not a quadratic residue mod 5) | — |
| 2 | 1 | $\pm 1 \equiv 1, 4$ | $(2, 1), (2, 4)$ |
| 3 | 1 | $\pm 1 \equiv 1, 4$ | $(3, 1), (3, 4)$ |
| 4 | 4 | $\pm 2 \equiv 2, 3$ | $(4, 2), (4, 3)$ |

Including the point at infinity $\mathcal{O}$, the group $E(\mathbb{F}_5)$ has **order 9**.

## Elliptic Curve Discrete Logarithm Problem (ECDLP)

Given an elliptic curve over a large finite field, a base point $P$, and the point $Q = kP$, it is computationally hard to determine the scalar $k$. This is the **Elliptic Curve Discrete Logarithm Problem (ECDLP)** and forms the security basis of ECC.

## Overview of ECC Cryptosystems

Every user has a **public key** (for encryption / signature verification) and a **private key** (for decryption / signature generation).

* **RSA** relies on modular exponentiation.
* **ECC** relies on elliptic curve point multiplication ($Q = dP$).

Common ECC protocols include:

* **Elliptic Curve ElGamal Encryption**
* **Elliptic Curve Diffie-Hellman (ECDH)** key exchange
* **Elliptic Curve Digital Signature Algorithm (ECDSA)**

## Key Pair Generation: Classical vs. ECC

### Classical Discrete Logarithm Key Pair Generation

* **Domain parameters:** $(p, q, g)$, where $p$ is prime and $g \in [1, p-1]$ has order $q$.
* **Input:** $(p, q, g)$
* **Output:** Public key $y$ and private key $x$.

1. Select private key $x \in_R [1, q - 1]$ uniformly at random.
2. Compute public key $y = g^x \bmod p$.
3. Return $(y, x)$.

### ECC Key Pair Generation

Let $E$ be an elliptic curve over a finite field $\mathbb{F}_p$, and let $P \in E(\mathbb{F}_p)$ be a base point of prime order $n$. The cyclic subgroup generated by $P$ is:

$$
\langle P \rangle = \{\mathcal{O}, P, 2P, 3P, \dots, (n-1)P\}
$$

* **Public domain parameters:** $(p, E, P, n)$.
* **Private key:** An integer $d$ selected uniformly at random from $[1, n - 1]$.
* **Public key:** The point $Q = dP$.