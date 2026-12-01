import { db } from './database';
import { Task } from './types';
export const taskStore = {
    list: (userId: string): Task[] =>
        db
            .prepare(
                'SELECT id,title,status,created_at as createdAt,user_id as userId FROM tasks WHERE user_id=? ORDER BY created_at DESC',
            )
            .all(userId) as unknown as Task[],
    get: (id: string, userId: string): Task | undefined =>
        db
            .prepare(
                'SELECT id,title,status,created_at as createdAt,user_id as userId FROM tasks WHERE id=? AND user_id=?',
            )
            .get(id, userId) as Task | undefined,
    create: (title: string, userId: string): Task => {
        const task: Task = {
            id: crypto.randomUUID(),
            title,
            status: 'todo',
            userId,
            createdAt: new Date().toISOString(),
        };
        db.prepare(
            'INSERT INTO tasks (id,user_id,title,status,created_at) VALUES (?,?,?,?,?)',
        ).run(task.id, task.userId, task.title, task.status, task.createdAt);
        return task;
    },
    update: (
        id: string,
        userId: string,
        change: Partial<Pick<Task, 'title' | 'status'>>,
    ): Task | undefined => {
        const current = taskStore.get(id, userId);
        if (!current) return undefined;
        const next = { ...current, ...change };
        db.prepare(
            'UPDATE tasks SET title=?,status=? WHERE id=? AND user_id=?',
        ).run(next.title, next.status, id, userId);
        return next;
    },
    delete: (id: string, userId: string): boolean =>
        Number(
            db.prepare('DELETE FROM tasks WHERE id=? AND user_id=?').run(id, userId)
                .changes,
        ) > 0,
    reset: (): void => {
        db.exec('DELETE FROM tasks; DELETE FROM users;');
    },
};
