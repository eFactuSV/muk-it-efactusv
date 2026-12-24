import { describe, expect, test } from '@odoo/hoot';
import { click, press, queryFirst } from '@odoo/hoot-dom';
import { animationFrame } from '@odoo/hoot-mock';
import { Component, xml } from '@odoo/owl';
import { mockService, mountWithCleanup, onRpc } from '@web/../tests/web_test_helpers';
import { defineMailModels } from '@mail/../tests/mail_test_helpers';

import { AttachmentCard } from '@muk_ai/core/attachment/attachment_card';
import { ChatComposer } from '@muk_ai/chat/composer/chat_composer';
import { ChatSidebar } from '@muk_ai/chat/sidebar/chat_sidebar';
import { ChatWindow } from '@muk_ai/chat/window/chat_window';

describe.current.tags('efactusv_ai_chat_theme');
defineMailModels();

async function mountWindow(props = {}) {
    onRpc('muk_ai.session', 'read', ({ args }) => [
        { id: args[0][0], name: 'Popout', state: 'done', events: [] },
    ]);
    mockService('muk_ai.chat_window', {
        state: { windows: [] },
        open: () => {},
        close: () => {},
        toggleMinimized: () => {},
        activeSessionId: null,
    });
    mockService('bus_service', {
        addChannel() {},
        deleteChannel() {},
        subscribe() {},
        unsubscribe() {},
    });
    await mountWithCleanup(ChatWindow, {
        props: {
            sessionId: 11,
            minimized: false,
            onClose: () => expect.step('close'),
            onToggleMinimized: () => expect.step('toggle'),
            ...props,
        },
    });
}

test('the window actions sit beside the header, not inside it', async () => {
    await mountWindow();
    expect('.mk_window_header .mk_window_btn').toHaveCount(0);
    expect('.mk_window > .mk_window_actions > .mk_window_btn[role=button]').toHaveCount(3);
    expect('.mk_window_header').toHaveAttribute('aria-expanded', 'true');
});

test('Enter and Space run a window action exactly once, other keys do nothing', async () => {
    await mountWindow();
    queryFirst('.mk_window_btn:eq(1)').focus();
    await press('ArrowRight');
    await animationFrame();
    expect.verifySteps([]);
    await press('Enter');
    await animationFrame();
    expect.verifySteps(['toggle']);
    queryFirst('.mk_window_btn:eq(2)').focus();
    await press(' ');
    await animationFrame();
    expect.verifySteps(['close']);
});

test('a chat opens from the keyboard and names the current one', async () => {
    const create_date = new Date().toISOString().slice(0, 19).replace('T', ' ');
    await mountWithCleanup(ChatSidebar, {
        props: {
            sessions: [
                { id: 1, name: 'Uno', state: 'done', create_date },
                { id: 2, name: 'Dos', state: 'done', create_date },
            ],
            activeSessionId: 1,
            onNew: () => {},
            onSelect: (id) => expect.step(id),
            onRename: () => {},
            onDelete: () => {},
        },
    });
    expect('.mk_sidebar_name[aria-current=page]').toHaveText('Uno');
    queryFirst('.mk_sidebar_name:contains(Dos)').focus();
    await press('Enter');
    expect.verifySteps([2]);
});

test('an attachment opens from the keyboard, its buttons keep their own action', async () => {
    await mountWithCleanup(AttachmentCard, {
        props: {
            attachment: { id: 7, filename: 'a.csv', mimetype: 'text/csv', size: 3 },
            removable: true,
            onOpen: () => expect.step('open'),
            onRemove: () => expect.step('remove'),
        },
    });
    queryFirst('.mk_att_card').focus();
    await press('Enter');
    expect.verifySteps(['open']);
    queryFirst('.mk_att_card_remove').focus();
    await press('Enter');
    expect.verifySteps(['remove']);
});

test('the text box points at the active slash command', async () => {
    class Parent extends Component {
        static components = { ChatComposer };
        static props = {};
        static template = xml`
            <ChatComposer value="'/'" placeholder="''" onInput="() => {}" onSend="() => {}"/>
        `;
    }
    await mountWithCleanup(Parent);
    await click('.mk_composer textarea');
    await animationFrame();
    const active = () =>
        document.getElementById(
            queryFirst('.mk_composer textarea').getAttribute('aria-activedescendant'),
        );
    const first = active();
    expect(first).toHaveAttribute('aria-selected', 'true');
    await press('ArrowDown');
    await animationFrame();
    expect(active()).not.toBe(first);
    expect(active()).toHaveAttribute('aria-selected', 'true');
    expect('.mk_slash_popover [aria-selected=true]').toHaveCount(1);
});
