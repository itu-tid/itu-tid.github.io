# Replacing localStorage with a Real Database

The to-do list works, and everything it knows dies with the browser that stored
it. This note replaces `localStorage` with a real database — Parse, on Back4App —
one operation at a time, in the app we already have. It assumes
[Backends and Low-Code Backends](Backends-and-Low-Code-Backends.md), and it
assumes you have met a promise: from the first `save()` onwards, everything you
ask the backend for arrives later.

## Connecting the app to a backend

Three steps, and none of them mentions a to-do: an app on Back4App, which hands you
the keys; the SDK in the project; and the connection configured with those keys. At
the end of them the app can reach a database, and has not yet put anything in it.

### Creating the backend for our app on Back4App
1. Create an account on Back4App
2. Create a app for your react application in Back4App (this is the backend of your application)
3. Somewhere in settings find `APP_ID` and `JAVASCRIPT_KEY` and `PARSE_SERVER_URL` and save them for later

### Installing the Javascript SDK so we can use it from React

```bash
npm install parse@8.6.0 events
npm list parse
```

Check what the second command prints. It should say **`parse@8.6.0`** — the version we use in the course. Asking for the version by name is what keeps everyone on the same one: with a bare `npm install parse`, `npm` is free to hand you an older release instead.

**Your Node version.** Run `node --version`: anything from **20.19 onwards** is fine. That floor comes from Vite rather than Parse — on an older Node `npm run dev` will not start at all, so you find out immediately. Parse itself declares support only for the long-term-support releases, so on Node 25 `npm` prints an `EBADENGINE` warning when you install it. It installs and works anyway; the warning is advisory and you can ignore it.

`parse` is the SDK. `events` is a library that Parse needs in order to run in the browser; without it, `Parse.initialize()` fails with `Emitter is not a constructor`.

That failure has a shape you will meet again: `npm run build` **succeeds**, with at most a warning in the output. The app only dies when someone loads it. A green build is not evidence that anything works.

### Initializing the connection to the backend

We put the following lines as early in the application as possible, e.g., in `App.jsx`. 

```js
import Parse from 'parse';

Parse.serverURL = "https://parseapi.back4app.com/"; // your PARSE_SERVER_URL
Parse.initialize("YOUR_APP_ID", "YOUR_JAVASCRIPT_KEY");
```

The initialization configures your react application to connect to
	- the server (`Parse.serverURL`)
	- the corresponding app (`YOUR_APP_ID`), because there might be multiple apps on the server

## Saving an object

```js
import Parse from 'parse';

// This next line is super advanced - it creates a Class! 
// How we do know, look on the next line, we create an object of that class there! 
const TodoItem = Parse.Object.extend("TodoItem");
const newItem = new TodoItem();

newItem.set("text", "Call the landlord");
newItem.set("done", false);

newItem.save()
	.then(onSuccessfulSave)
	.catch(onError);

function onSuccessfulSave(savedItem) {
	alert("saved a todo with id: " + savedItem.id);
}

function onError(error) {
	alert(error.message);
}
```

Steps:
1. `Parse.Object.extend("TodoItem")` creates a class for the object
2. `save()` - sends the data to the server
3. `save()` returns a *promise*: `.then()` runs if it worked, `.catch()` runs if it did not

This code does not float somewhere in the component: it goes **in the event handler** — the function that already runs when the user submits the form. Adding a to-do is something the user *does*, and the save is part of doing it.

The callback is called `onSuccessfulSave` rather than `onSave` on purpose: `save` in the app means the button the user pressed, and `save()` here means the round trip to the database. `onSuccessfulSave` also says the thing that matters about it — it runs only if the database said yes.

### Classes created with `Parse.Object.extend`  correspond to tables in the database

Thus in JS you create an object of that class and when you save it it gets automatically saved in the database. 

### If a class created with ``Parse.Object.extend`` does not exist in the database, it is automatically created

The `TodoItem` class is automatically created in the database if it didn't exist. This behavior can be turned off, and we *will* turn off next week. You will see why. 

### The promise can be written also with anonymous functions
The two functions are given names on purpose. Written inline it is the same code, and that is the form you will meet often, especially in the examples, tutorials, and AI-generated code. 

```js
newItem.save()
	.then((savedItem) => alert("saved a todo with id: " + savedItem.id))
	.catch((error) => alert(error.message));
```

Names make it easier to read. Compare the above once more with the code below: 

```js
newItem.save()
	.then(onSuccessfulSave)
	.catch(onError);

function onSuccessfulSave(savedItem) {
	alert("saved a todo with id: " + savedItem.id);
}

function onError(error) {
	alert(error.message);
}
```





## Reading objects

### A query names a class, adds constraints, and runs with `find()`

The simplest type of query 
- is created **for a specific class** 
- given some **some constraints**
- then **executed with `find()`**

```js
const TodoItem = Parse.Object.extend("TodoItem");

// we are creating a query object for objects of type TodoItem
const query = new Parse.Query(TodoItem);

query.equalTo("done", false);
query.ascending("createdAt");

// await 
const results = await query.find();

for (const item of results) {
	console.log(item.id + " - " + item.get("text"));
}
```


`find()` returns a promise as well. From here on we use `await` rather than `.then()`, because the code then reads in the order in which it happens.

> **`await` and `.then()` are the same promise, handled two ways.**
> `.then(f)` says *when the answer arrives, call `f` with it* — and the lines after it run immediately, before `f` ever does.
> `await` says *stop here until the answer arrives, then carry on with it in hand* — so the next line is the next thing that happens.
>
> Nothing changes on the network; what changes is whether your code reads top to bottom or is cut into callbacks. The price of `await` is that it is only allowed inside a function marked `async`, which is why `async` starts appearing on our handlers below.



References:
- [Query Constraints](https://docs.parseplatform.org/js/guide/#query-constraints)
- [Queries on Strings](https://docs.parseplatform.org/js/guide/#queries-on-string-values)



## Putting the snippets into the app

You already have a working app. It has a list, a form, a checkbox and a delete button, and at the bottom of `ToDoList.jsx` it has this:

```jsx
useEffect(() => {
	localStorage.setItem("todos", JSON.stringify(todos));
}, [todos]);
```

One line, and everything is saved. Whenever anything about any to-do changes, the entire array is serialized and written again.

### The whole-array write is the first thing that has to go

With `localStorage` that line is free. It is the same machine, the list is a few kilobytes, and nobody notices.

Now put a network in the middle. Ticking one checkbox would upload every to-do you own. Two people editing the same list would overwrite each other wholesale, because each of them is writing the entire list as they last saw it. And there is no operation in the database for *replace everything*; there are operations for one object at a time.

So the single effect that wrote everything becomes **one call per change**:

| User action      | In the database            |
| ---------------- | -------------------------- |
| adds a to-do     | create one object          |
| ticks a checkbox | save one object            |
| presses Delete   | destroy one object         |
| opens the page   | find all the objects, once |

**This is not a Parse rule. It is what having a backend means.**

We now go through that table one row at a time. All four end up in the same file, `ToDoList.jsx`, in the handlers that are already there.

## The four operations

### Creating: in the handler that adds a to-do

```jsx
const TodoItem = Parse.Object.extend("TodoItem");

async function handleAdd(newTask) {
	const item = new TodoItem();
	item.set("text", newTask);
	item.set("done", false);
	const saved = await item.save();

	setTodos([...todos, { id: saved.id, text: saved.get("text"), done: saved.get("done") }]);
}
```

Two things happen, and the order matters: **first the database, then the state**. If the save fails, the to-do never appears on the screen — which is the truth.

What `save()` gives back is a Parse object, and the component has been working with plain `{ id, text, done }` all along, so we unpack it on the way into the state. 

**Note:** that `id` is the one thing that is not a field: it lives on the object itself, not behind `get()`.

That `id` also retires something. Until now each to-do got its React key from `crypto.randomUUID()`, a value invented in the browser purely to stop React warning about a list without keys. The database has a better one. `objectId` is unique because the database guarantees uniqueness, it is the same value on every device that loads the list, and it survives a refresh, which a generated key never did. From here on the key in the JSX is the row's real identity instead of a number we made up.

### Reading: once, when the page opens

Reading already happened once, when the component mounted — but it happened *while* it mounted:

```jsx
let [todos, setTodos] = useState(loadTodos);   // reads localStorage, synchronously
```

`localStorage` could answer inside that line. A database cannot: `find()` hands back a promise, and `useState` needs a value now. So the read moves out of the initial state and into an effect that runs once, after the first render:

```jsx
useEffect(() => {

	async function load() {
		const query = new Parse.Query(TodoItem);
		query.ascending("createdAt");
		const results = await query.find();

		setTodos(results.map((each) => ({
			id: each.id,
			text: each.get("text"),
			done: each.get("done"),
		})));
	}
	
	load();
	
}, []);
```

The empty `[]` is essential: it says *run this once, when the component first appears*. Without it the effect would run after every change to `todos` — and since it ends by setting `todos`, each load would trigger the next one.

Notice what the state now starts as: `useState([])`, an empty list. Not because the list is empty, but because we do not know yet. We will come back to that.

#### Why not `useEffect(async () => ...)`

Because React reads whatever an effect returns as its **cleanup function** — the thing to call when the component goes away. An `async` function always returns a promise, so React would be handed a promise where it expects a function.

So the asynchronous work goes into a *separate* function; the effect calls it and returns nothing. Where you declare that function is then up to you. Above, it sits inside the effect, which is what most codebases that fetch will show you: it is used nowhere else, so it lives where it is used.

The other option is to declare it in the component body:

```jsx
async function loadTodos() {
	// ... the same body
}

useEffect(() => {
	loadTodos();
}, []);
```

which is what `todo-26` does, and what the room preferred when we put both on screen. It reads as a function and a call to it — a plainer shape than declaring a function and invoking it on the next line, and one you can copy out on its own. The cost is that the loading logic no longer sits beside the `[]` that says when it runs.

Either is correct. The only rule is that **the effect itself must not be `async`**.

A footnote if you run the linter: with the function declared outside, `react-hooks/set-state-in-effect` warns about `setTodos`. The warning is wrong — that `setTodos` is behind an `await`, so it is not synchronous — but the rule cannot see through the declaration to find out. Inside the effect it stays quiet; outside, it is noise you should recognise rather than obey.

### Updating: only the field that changed

Ticking a checkbox means changing one field of one row. We do **not** need to download the row first:

```jsx
async function handleToggle(id) {

	const todo = todos.find((each) => each.id === id);

	const item = TodoItem.createWithoutData(id);
	item.set("done", !todo.done);
	await item.save();

	setTodos(todos.map((each) => (each.id === id ? { ...each, done: !each.done } : each)));
}
```

The order is the same as in the create, and here the reason is sharper. Suppose the state went first: the checkbox ticks immediately, then the save fails — server down, network gone — and the screen now shows a to-do as done while the database says it is not. The app has told the user something untrue, and they will find out the next time they open it somewhere else.

You can watch this happen. Turn the network off in the browser's devtools and tick a checkbox: `save()` rejects, the line below it never runs, and the checkbox stays where it was. Nothing changes on screen, which is the truth.

`createWithoutData(id)` deserves the objection: **why don't we look the object up first?**

The obvious version is this, and it works:

```js
const item = await new Parse.Query(TodoItem).get(id);   // ask the server for the to-do
item.set("done", done);
await item.save();                                      // ask it again, to change one field
```

Two round trips, and the first one downloads a to-do we already have on screen only to throw it away.


#### A Parse object is not a *copy of a row* but rather a handle to a row.

The intuition tells us that a Parse object is a *copy of a row*. It is not. It is a handle to a row. A reference to it. 

An object is a **handle to a row** — and a handle needs only the id. `createWithoutData(id)` builds one out of thin air, and `save()` sends only the fields you actually changed, so what crosses the network is `{done: true}` and an id.

The handle has one blind spot, worth knowing before the group project. Because we never read the row, we never learn what it says *now*: `!todo.done` is computed from our own copy, which was accurate when the page loaded. If somebody else has ticked the same to-do since — your flatmate, on their phone, against the same database — you are flipping a value that is already stale. With one person and one list this never bites. With two people writing to the same row, the round trip you saved is the price of being right, and `new Parse.Query(TodoItem).get(id)` is how you pay it.

### Deleting: the same handle, destroyed

To destroy a row you need to know *which* row, and nothing else:

```jsx
async function handleDelete(idToDelete) {
	const item = TodoItem.createWithoutData(idToDelete);
	await item.destroy();

	setTodos(todos.filter((each) => each.id !== idToDelete));
}
```

### The four of them, in one file

```jsx
import { useState, useEffect } from "react";
import Parse from "parse";

const TodoItem = Parse.Object.extend("TodoItem");

export default function ToDoList({ firstName }) {
	const [todos, setTodos] = useState([]);

	useEffect(() => {
		async function load() {
			const query = new Parse.Query(TodoItem);
			query.ascending("createdAt");
			const results = await query.find();

			setTodos(results.map((each) => ({
				id: each.id,
				text: each.get("text"),
				done: each.get("done"),
			})));
		}
		load();
	}, []);

	async function handleAdd(newTask) {
		const item = new TodoItem();
		item.set("text", newTask);
		item.set("done", false);
		const saved = await item.save();

		setTodos([...todos, { id: saved.id, text: saved.get("text"), done: saved.get("done") }]);
	}

	async function handleToggle(id) {
		const todo = todos.find((each) => each.id === id);

		const item = TodoItem.createWithoutData(id);
		item.set("done", !todo.done);
		await item.save();

		setTodos(todos.map((each) => (each.id === id ? { ...each, done: !each.done } : each)));
	}

	async function handleDelete(idToDelete) {
		const item = TodoItem.createWithoutData(idToDelete);
		await item.destroy();

		setTodos(todos.filter((each) => each.id !== idToDelete));
	}

	// ... the JSX is unchanged
}
```

The `useEffect` that used to synchronize the app with `localStorage` is gone, because there is nothing left for it to synchronize. Every handler does the same two things in the same order: **change the database, then change the state**.

The app now works against a real database, and two people opening it see the same list.

### What we have just written has a name: CRUD

Four operations, and between them they are most of what any application does to its data:

| CRUD       | The user...           | In Parse                                            |
| ---------- | --------------------- | --------------------------------------------------- |
| **C**reate | adds a to-do          | `new TodoItem()`, `set()`, `save()`                 |
| **R**ead   | opens the page        | `new Parse.Query(TodoItem)`, `find()`               |
| **U**pdate | ticks a checkbox      | `createWithoutData(id)`, `set()`, `save()`          |
| **D**elete | presses Delete        | `createWithoutData(id)`, `destroy()`                |

You will meet the acronym in documentation, in job ads, and in the exam. It is worth noticing how little there is to it: you have now written all four, and the rest of the course is mostly about doing them *safely*, and against [more than one class at a time](Relationships-Between-Object-Classes.md) (both next week), and *efficiently* (the week after).



## Code organization

Look at the one file above once more. `TodoItem` is set up there, the three-line unpacking of a Parse object into `{ id, text, done }` appears twice, and the component that draws a list of to-dos is also the component that knows a field is called `"text"`. It works, and it is already getting hard to read — and this is one class and four operations.

### Rendering the UI and talking to the database are two different jobs

So, instead of calling Parse directly from our UI components, we put those calls in their own file — a **service layer**.

Without one, a component both renders the UI *and* talks to the database, which are two responsibilities (see the **Single Responsibility Principle**, in the further reading). Components get longer, and the same four lines of Parse setup get copied into every one of them:

```js
// in the component - messy, and about to be duplicated in the next component
const TodoItem = Parse.Object.extend("TodoItem");
const item = new TodoItem();
item.set("text", text);
item.set("done", false);
await item.save();
```

With a service layer the component says what it wants:

```js
// in the component - clean, simple
await createTodo(text);
```

### Only one file should know that a field is called `text`

Our services folder starts with a single file, `src/services/todoService.js`:

```js
import Parse from "parse";

const TodoItem = Parse.Object.extend("TodoItem");

// React is happier with plain JS objects than with Parse objects,
// and this is also where we unify the treatment of `id` with the other fields
function toPlainObject(parseObject) {
	return {
		id: parseObject.id,
		text: parseObject.get("text"),
		done: parseObject.get("done"),
	};
}

export async function fetchTodos() {
	const query = new Parse.Query(TodoItem);
	query.ascending("createdAt");   // oldest first
	const results = await query.find();
	return results.map(toPlainObject);
}

export async function createTodo(text) {
	const item = new TodoItem();
	item.set("text", text);
	item.set("done", false);
	return toPlainObject(await item.save());
}

export async function setTodoDone(id, done) {
	const item = TodoItem.createWithoutData(id);
	item.set("done", done);
	return toPlainObject(await item.save());
}

export async function deleteTodo(id) {
	const item = TodoItem.createWithoutData(id);
	await item.destroy();
}
```

`toPlainObject` is the only place in the whole app that knows a field is called `"text"`. Everywhere else, a to-do is `{ id, text, done }` — the same shape it had when it lived in `localStorage`, which is why the components barely change.

`createWithoutData(id)` is the same handle-to-a-row trick we used in the handlers above: `setTodoDone` and `deleteTodo` never read the row they are about to change.

### The component keeps its shape, and loses every mention of Parse

The component keeps exactly the shape it had a page ago. What changes is that no line of it mentions Parse any more — each handler says *what it wants*, and the service says how:

```jsx
import { useState, useEffect } from "react";
import { fetchTodos, createTodo, setTodoDone, deleteTodo } from "../services/todoService";

export default function ToDoList({ firstName }) {
	const [todos, setTodos] = useState([]);

	useEffect(() => {
		async function load() {
			setTodos(await fetchTodos());
		}
		load();
	}, []);

	async function handleAdd(newTask) {
		const created = await createTodo(newTask);
		setTodos([...todos, created]);
	}

	async function handleDelete(idToDelete) {
		await deleteTodo(idToDelete);
		setTodos(todos.filter((each) => each.id !== idToDelete));
	}

	async function handleToggle(id) {
		const todo = todos.find((t) => t.id === id);
		await setTodoDone(id, !todo.done);
		setTodos(todos.map((t) => (t.id === id ? { ...t, done: !t.done } : t)));
	}

	// ... the JSX is unchanged
}
```

Same two things in the same order as before — **change the database, then change the state** — but a handler is now three lines you can read at a glance, and `"text"`, `"done"` and `TodoItem` appear in exactly one file in the whole app.

The version above is not finished: it assumes the data arrives. What a component has to show while it has not arrived — and when it never does — is [The Three States of Remote Data](../React/The-Three-States-of-Remote-Data.md), which every component you write from here on will need.


## What came up in the lecture

Things that happened while this was coded live, rather than things that were planned.

### `Parse.Object.extend` is not how you declare a class

Asked in class what that line actually is, given that it is plainly not JavaScript class syntax. It is not. It is closer to a small language of its own, built out of function calls, which produces a class *at runtime*. You can tell it really is a class, because `new TodoItem()` works and `new` only works on classes.

The same magic maps it onto a table you never created. That is the deal Parse offers, and it is worth naming it as a deal: a great deal of typing disappears, and in exchange you do not know exactly how your class became a table. Most of the time that is fine. It stops being fine on the day the mapping does something you did not expect.

### A word about the exam

Said in the room, and repeated here for whoever was not: `useState` and `useEffect` are the floor. There is nothing more basic in React than those two. `useEffect(..., [])` meaning *run once, when the component first appears* is the kind of thing you will be asked to explain, and not being able to is the sort of gap that fails an exam by itself. If the empty array is still mysterious, go back to [useEffect and localStorage](../React/The-useEffect-Hook.md) before next week.

### "API" turned out to mean four different things

`save()` prompted the question of what an API actually is, and answering it took a quarter of the lecture, because the word is doing at least four jobs at once: the **browser API** (`history.back()`, speech recognition — the functions and classes the browser hands your code), an **SDK** like the Parse one you are using, an **HTTP API** whose operations are URLs you send requests to, and a **REST API**, a strict subset of that with firm rules about naming — rules most projects claim to follow and quietly do not.

The part that belongs to this note: your `item.save()` becomes an HTTP request. The app id and the JavaScript key travel with *every* call, because HTTP is stateless and the server remembers nothing about you between requests; the object goes up as JSON and comes back as JSON. The SDK exists so that you never write that by hand.

### The keys are written in plain text in every request your app sends

Open your own to-do app, open the developer tools on the **Network** tab, and tick a checkbox. One request appears. Click it, and look at what your app sent:

```
POST https://parseapi.back4app.com/parse/classes/TodoItem/AbC123xY

{"done":true, "_method":"PUT",
 "_ApplicationId":"YOUR_APP_ID",
 "_JavaScriptKey":"YOUR_JS_KEY"}
```

There they are. Not hidden in the bundle, not obfuscated: **in the body of every single request**, put there by your own code. `_ApplicationId` and `_JavaScriptKey` say **which application is calling**. Every visitor has them. They identify your app, and they prove nothing about the person using it.

Anybody who can open your app can read them. That is not a bug in Parse, and there is no setting that fixes it: a key that the browser must send is a key the browser's owner can read. The request also shows the **class name** (`TodoItem`) and the **object id**, so a stranger now knows what your tables are called, and can address individual rows in them. What to do about that is the subject of [next week](Authorization-and-ACL-in-Parse.md).

We went into it far enough in the room for now; the rest, including calling the same server with `curl` and `fetch` instead of the SDK, is in [Web Service APIs](Web-Service-APIs.md), which comes back later in the course next to efficient communication with the backend.

## Exam Questions

### 1. What does CRUD stand for and what do each of the letters represent?

### 2. Explain what this code does:
```js
const TodoItem = Parse.Object.extend("TodoItem");
const newItem = new TodoItem();
newItem.set("text", "Buy milk");
newItem.set("done", false);
await newItem.save();
```

### 3. Once the to-dos live on a server, this one line has to become several separate calls. For each thing the user can do in the app, name the database operation that replaces it.
```jsx
useEffect(() => {
  localStorage.setItem("todos", JSON.stringify(todos));
}, [todos]);
```

### 4. What are two benefits of placing this code in a separate service file rather than directly in a React component?
```js
export async function fetchTodos() {
  const query = new Parse.Query(TodoItem);
  query.ascending("createdAt");
  const results = await query.find();
  return results.map(toPlainObject);
}
```

### 5. How would you query all TodoItems where done is false, ordered by creation date?

### 6. Your `loadTodos` queries the database, builds an array of to-dos, and ends with `return todos`. It is called from a `useEffect`, and nothing appears on screen. Why does returning the data achieve nothing here, and what must the function end with instead?

### 7. A query returns the right number of rows, but every to-do renders blank. What is wrong, and why does `id` keep working when `text` does not?

## References

The documentation on ParsePlatform.org
- [Getting Started Guide](https://docs.parseplatform.org/js/guide/#getting-started) - extensive reference for everything ParseJS


<!-- Staff notes, hidden from the published page and the chapter.
History
- Sep '26 - Restructured. Authentication moved out to the Authorization note (auth + authz belong together).
            The lecture is now "replace localStorage with a real DB", worked on todo-26 rather than on GameScore.
            Service layer moved here from the Authorization note, since the need arises here.
            Modeling appears only where relationships appear. Arrays and Parse.Relation demoted to warnings.
            Vite detour deleted: `npm install parse events` + a bare `import Parse from 'parse'` works in dev
            and in a production build (verified against parse 8.6.0 / vite 7.3.6).
- Sep '26 - Relationships moved out to its own note and into the following week, where it is actually taught.
            Material from the 17 Sep session folded in: four fixes in the body where the gap was, the rest
            under "What came up in the lecture".
- Oct '25 - Improved structure - made the page more stand-alone - less external references
- Nov '24 - better organized the references
To do
- Nov '24 - spend more time discussing the Relationships
- Sep '26 - todo-26 still needs the matching commit: `npm install parse@8.6.0 events`, per-item CRUD in the component, the three states.
- Sep '26 - demo each snippet twice: first in the `node` REPL against the backend (so they see they can test without the UI), then moved into the React app. Worth doing for create and read; implied after that.
- Sep '26 - the service layer at the end is the time-permitting tail. If time runs short, stop after CRUD-in-one-file and do the refactoring next time. Do not start the account creation instead - the pain has to be felt before the refactoring lands.
- Sep '26 - mail the students before the lecture: check `node --version`, install Node 20/22/24.
-->
