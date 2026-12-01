import {
    createHmac,
    randomBytes,
    scryptSync,
    timingSafeEqual,
} from 'node:crypto';
import { NextFunction, Request, Response } from 'express';
import { db } from './database';

const secret = process.env.AUTH_SECRET || 'development-only-secret-change-me';
export interface AuthRequest extends Request {
    user?: { id: string; email: string };
}
const digest = (password: string, salt = randomBytes(16).toString('hex')) =>
    `${salt}:${scryptSync(password, salt, 64).toString('hex')}`;
export const createUser = (email: string, password: string) => {
    const user = {
        id: crypto.randomUUID(),
        email: email.toLowerCase(),
        passwordHash: digest(password),
        createdAt: new Date().toISOString(),
    };
    db.prepare(
        'INSERT INTO users (id,email,password_hash,created_at) VALUES (?,?,?,?)',
    ).run(user.id, user.email, user.passwordHash, user.createdAt);
    return { id: user.id, email: user.email };
};
export const findUser = (email: string) =>
    db
        .prepare(
            'SELECT id,email,password_hash as passwordHash FROM users WHERE email=?',
        )
        .get(email.toLowerCase()) as
    { id: string; email: string; passwordHash: string } | undefined;
export const verifyPassword = (password: string, stored: string) => {
    const [salt, expected] = stored.split(':');
    const actual = digest(password, salt).split(':')[1];
    return (
        Boolean(expected) &&
        timingSafeEqual(Buffer.from(expected, 'hex'), Buffer.from(actual, 'hex'))
    );
};
export const tokenFor = (user: { id: string; email: string }) => {
    const payload = Buffer.from(
        JSON.stringify({ ...user, exp: Date.now() + 28800000 }),
    ).toString('base64url');
    return `${payload}.${createHmac('sha256', secret).update(payload).digest('base64url')}`;
};
export const requireAuth = (
    req: AuthRequest,
    res: Response,
    next: NextFunction,
): void => {
    const token = req.header('authorization')?.replace(/^Bearer\s+/i, '');
    const [payload, signature] = token?.split('.') || [];
    const expected = createHmac('sha256', secret)
        .update(payload || '')
        .digest('base64url');
    if (
        !payload ||
        !signature ||
        !timingSafeEqual(Buffer.from(signature), Buffer.from(expected))
    ) {
        res.status(401).json({ error: 'Authentication required' });
        return;
    }
    try {
        const claims = JSON.parse(Buffer.from(payload, 'base64url').toString()) as {
            id: string;
            email: string;
            exp: number;
        };
        if (claims.exp < Date.now()) throw new Error('expired');
        req.user = { id: claims.id, email: claims.email };
        next();
    } catch {
        res.status(401).json({ error: 'Expired or invalid token' });
    }
};
