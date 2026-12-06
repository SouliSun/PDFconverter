import { Link } from 'react-router-dom'

export default function Card({ fileImg, fileName, fileDescription, to }) {
    return (
        <Link className="card-link" to={to}>
            <article className="card">
                <img className="card-img" src={fileImg} alt="" />
                <h3>{fileName}</h3>
                <p>{fileDescription}</p>
            </article>
        </Link>
    )
}